# AGPL-3.0 License. Copyright © 2026 Ellen Red


import json
import urllib.request
import urllib.error
import re
from decimal import Decimal, InvalidOperation, ROUND_DOWN
from typing import Any, Dict, List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import hashlib
import atexit


def call_rpc(
    host: str,
    port: int,
    auth_header: str,
    method: str,
    params: Optional[List[Any]] = None,
) -> Dict[str, Any]:

    url = f'http://{host}:{port}'
    headers = {
        'Content-Type': 'application/json',
        'User-Agent': 'python-explorer-client/2026-secure',
        'Authorization': auth_header,
    }

    payload = {
        'jsonrpc': '2.0',
        'id': 'explorer-call',
        'method': method,
        'params': params if params is not None else []
    }
    json_data = json.dumps(payload).encode('utf-8')

    req = urllib.request.Request(url, data=json_data, headers=headers, method='POST')

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            raw_data = response.read()

            if len(raw_data) == 0:
                return {
                    'success': False,
                    'data': 'Empty response from RPC server.',
                    'error_code': None
                }

            text_data = raw_data.decode('utf-8', errors='strict')
            result = json.loads(text_data)

            if not isinstance(result, dict):
                return {
                    'success': False,
                    'data': 'Unexpected response format from RPC server.',
                    'error_code': None
                }

            if 'error' in result and result['error'] is not None:
                err = result['error']

                if isinstance(err, dict):
                    code = err.get('code')
                    message = err.get('message', 'Unknown RPC error')
                    data_payload = err.get('data')

                    if code == -5:
                        final_msg = f'RPC Validation Error (-5): {message}'

                        return {
                            'success': False,
                            'data': final_msg,
                            'error_code': -5,
                            'raw_error': err
                        }

                    else:
                        return {
                            'success': False,
                            'data': f'RPC Error ({code}): {message}',
                            'error_code': code,
                            'raw_error': err
                        }
                else:
                    return {
                        'success': False,
                        'data': f'RPC Error: {str(err)}',
                        'error_code': None
                    }

            if 'result' not in result:
                return {
                    'success': False,
                    'data': 'Missing "result" field in the RPC response.',
                    'error_code': None
                }

            return {
                'success': True,
                'result': result['result'],
                'data': result['result'],
                'error_code': None
            }

    except urllib.error.HTTPError as e:
        reason = e.reason if e.reason else 'Unknown HTTP error'
        return {
            'success': False,
            'data': f'HTTP Error {e.code}: {reason}',
            'error_code': e.code
        }

    except urllib.error.URLError as e:
        reason_str = str(e.reason) if e.reason else 'Unknown connection issue'
        if 'Connection refused' in reason_str or 'ECONNREFUSED' in reason_str:
            return {
                'success': False,
                'data': 'Unable to Connect: Is bitcoind running and configured for localhost?',
                'error_code': 'ECONNREFUSED'
            }
        return {
            'success': False,
            'data': 'Failed to connect to RPC service.',
            'error_code': 'CONNECTION_FAILED'
        }

    except json.JSONDecodeError:
        return {
            'success': False,
            'data': 'Invalid JSON received from RPC server.',
            'error_code': 'JSON_DECODE_ERROR'
        }

    except Exception as e:
        return {
            'success': False,
            'data': f'An unexpected error occurred: {str(e)}',
            'error_code': 'UNEXPECTED'
        }


#################
# Blockchain Info
#################
def node_connection(host, port, auth_header) -> Dict[str, Any]:
    resp = call_rpc(host, port, auth_header, 'getblockchaininfo')
    if not resp['success']:
        return resp
    return {
        'success': True,
        'data': f'Connection Status: successfully connected to Bitcoin Testnet4 node.'
    }

def node_sync(host, port, auth_header) -> Dict[str, Any]:
    try:
        resp = call_rpc(host, port, auth_header, 'getblockchaininfo')
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'is_synced': None,
        }

    if not resp.get('success'):
        return resp

    data = resp.get('data', {})
    if not isinstance(data, dict):
        return {
            'success': False,
            'error': 'Unexpected response format: "data" is not a dict',
            'is_synced': None,
        }

    initial_block_download: Optional[bool] = data.get('initialblockdownload')
    is_synced = initial_block_download is False
    status_code = (
        'SYNCED' if is_synced
        else 'DOWNLOADING' if initial_block_download is True
        else 'UNKNOWN'
    )

    return {
        'success': True,
        'is_synced': is_synced,
        'status_code': status_code,
        'sync_details': {
            'initialblockdownload': initial_block_download,
        },
    }


####################
# Address Validation
####################
def validate_address(host, port,auth_header, address):
    resp = call_rpc(host, port, auth_header, 'validateaddress', [address])

    if not resp['success']:
        return resp

    result = resp['data']

    is_valid = result.get('isvalid', False)

    if not is_valid:
        return {
            'success': False,
            'data': f'Only Bitcoin Testnet4 Taproot (Bech32m) Addresses are allowed. Example: tb1p0vu3rdh27s80qkzw8sy5tcu3zshz4ljtsvmk66zx6467kvw54dhsnhnwsy'
        }

    is_witness = result.get('iswitness', False)
    witness_version = result.get('witness_version')
    witness_program = result.get('witness_program', '')

    if not is_witness:
        return {
            'success': False,
            'data': (
                f'Only Bitcoin Testnet4 Taproot (Bech32m) Addresses are allowed. Starts with "tb1p", alphanumeric, small letters, 64 charcters only. Example: tb1p0vu3rdh27s80qkzw8sy5tcu3zshz4ljtsvmk66zx6467kvw54dhsnhnwsy'
            )
        }

    if witness_version != 1:
        return {
            'success': False,
            'data': (
                 f'Only Bitcoin Testnet4 Taproot (Bech32m) Addresses are allowed. Starts with "tb1p", alphanumeric, small letters, 64 charcters only.  Example: tb1p0vu3rdh27s80qkzw8sy5tcu3zshz4ljtsvmk66zx6467kvw54dhsnhnwsy'
            )
        }

    if len(witness_program) != 64:
        return {
            'success': False,
            'data': (
                f'Only Bitcoin Testnet4 Taproot (Bech32m) Addresses are allowed. Starts with "tb1p", alphanumeric, small letters, 64 charcters only.  Example: tb1p0vu3rdh27s80qkzw8sy5tcu3zshz4ljtsvmk66zx6467kvw54dhsnhnwsy'
            )
        }

    if not address.lower().startswith('tb1p'):
        return {
            'success': False,
            'data': (
                f'Only Bitcoin Testnet4 Taproot (Bech32m) Addresses are allowed. Starts with "tb1p", alphanumeric, small letters, 64 charcters only.  Example: tb1p0vu3rdh27s80qkzw8sy5tcu3zshz4ljtsvmk66zx6467kvw54dhsnhnwsy'
            )
        }

    formatted_json = json.dumps(result, indent=4, separators=(',', ': '))

    return {
        'success': True,
        'data': (
            f'Address Validation Result:\n'
            f'Address: {address}\n'
            f'Valid: {is_valid}\n'
            f'SegWit: {is_witness}\n'
            f'Witness Version: {witness_version} (Taproot)\n'
            f'Witness Program: {witness_program}\n'
            f'ScriptPubKey: {result.get("scriptPubKey", "")}\n\n'
            f'Full validateaddress response:\n{formatted_json}\n'
        )
    }


####################
# Check Balance & TX
####################
def rpc_scan_address_utxos(host, port, auth_header, address):
    try:
        resp = call_rpc(
            host=host, port=port, auth_header=auth_header,
            method='scantxoutset', params=['start', [f"addr({address})"]]
        )
    except Exception as e:
        return {'success': False, 'data': f'RPC call "scantxoutset" failed: {e}'}

    if not resp.get('success'):
        return resp

    result = resp.get('data', {})
    if not result.get('success'):
        err_msg = result.get('error', {}).get('message', 'Unknown scantxoutset error')
        return {'success': False, 'data': err_msg}

    raw_unspents = result.get('unspents', [])
    unspents = []
    total_balance = Decimal('0')

    for u in raw_unspents:
        try:
            amount = Decimal(str(u.get('amount', '0')))
        except InvalidOperation:
            continue  

        if amount == 0:
            continue  

        unspents.append(u)
        total_balance += amount

    return {
        'success': True,
        'data': {
            'unspents': unspents,
            'total_balance': total_balance,
        }
    }


def rpc_get_transaction_details(host, port, auth_header, txid):
    if not isinstance(txid, str):
        return {'success': False, 'data': 'TXID must be a string.'}

    txid = txid.strip()
    if len(txid) != 64 or not re.fullmatch(r'[0-9a-fA-F]+', txid):
        return {'success': False, 'data': 'TXID must be a valid 64-character hex string.'}

    try:
        resp = call_rpc(
            host=host, port=port, auth_header=auth_header,
            method='getrawtransaction', params=[txid, True]
        )
    except Exception as e:
        return {'success': False, 'data': f'RPC call "getrawtransaction" failed: {e}'}

    if not resp.get('success'):
        return resp

    tx_data = resp.get('data')
    if tx_data is None:
        return {'success': False, 'data': 'No transaction data returned.'}

    return {'success': True, 'data': tx_data}


def _normalize_tx_for_sorting(tx: Dict[str, Any]) -> int:
    block_height = tx.get('blockheight')
    confirmations = tx.get('confirmations', 0)

    if block_height is not None and block_height >= 0:
        return block_height
    elif confirmations > 0:
        return confirmations
    else:
        return 0


def _resolve_sender_addresses(
        vin_list: List[Dict[str, Any]],
        host: str, port: int, auth_header: str,
        tx_cache: Dict[str, Any]) -> List[str]:
    sender_addresses = set()
    resolved = set()

    for vin in vin_list:
        if vin.get('coinbase'):
            continue

        ref_txid = vin.get('txid')
        ref_vout = vin.get('vout')

        if not ref_txid or ref_vout is None:
            continue
        if ref_txid in resolved:
            continue
        resolved.add(ref_txid)

        if ref_txid not in tx_cache:
            tx_res = rpc_get_transaction_details(host, port, auth_header, ref_txid)
            if not tx_res.get('success'):
                continue
            ref_tx = tx_res.get('data')
            if ref_tx is None:
                continue
            tx_cache[ref_txid] = ref_tx

        ref_tx = tx_cache[ref_txid]
        vout_arr = ref_tx.get('vout', [])

        if isinstance(ref_vout, int) and 0 <= ref_vout < len(vout_arr):
            script_pub_key = vout_arr[ref_vout].get('scriptPubKey', {})            

            addrs = []
            if script_pub_key.get('address'):
                addrs.append(script_pub_key['address'])
            if script_pub_key.get('addresses'):
                addrs.extend(script_pub_key['addresses'])
            if addrs:
                sender_addresses.update(addrs)

    return sorted(sender_addresses)


def fetch_latest_balance_transactions(host, port, auth_header, address, limit=30):
    scan_res = rpc_scan_address_utxos(host, port, auth_header, address)
    if not scan_res['success']:
        return scan_res

    scan_data = scan_res['data']
    unspents = scan_data['unspents']
    total_balance = scan_data['total_balance']

    tx_groups: Dict[str, List[Dict[str, Any]]] = {}
    for u in unspents:
        txid = u.get('txid')
        if not txid:
            continue
        tx_groups.setdefault(txid, []).append({
            'vout': u.get('vout'),
            'amount': Decimal(str(u.get('amount', '0')))
        })

    txids = list(tx_groups.keys())
    confirmed_txs: List[Dict[str, Any]] = []
    tx_cache: Dict[str, Any] = {}

    def fetch_tx(txid: str):
        return txid, rpc_get_transaction_details(host, port, auth_header, txid)

    if txids:
        with ThreadPoolExecutor(max_workers=min(10, len(txids))) as executor:
            futures = {executor.submit(fetch_tx, txid): txid for txid in txids}
            for future in as_completed(futures):
                txid, tx_res = future.result()

                if not tx_res['success']:
                    confirmed_txs.append({
                        'txid': txid,
                        'error': tx_res['data'],
                        'inputs': [],
                        'recipients': [],
                        'sender': None,
                        'received_outputs': []
                    })
                    continue

                tx = tx_res['data']
                tx_cache[txid] = tx

                confirmations = tx.get('confirmations', 0)
                vin_list = tx.get('vin', [])
                outputs = tx.get('vout', [])

                inputs = []
                for vin in vin_list:
                    inputs.append({
                        'txid': vin.get('txid'),
                        'vout': vin.get('vout'),
                        'sequence': vin.get('sequence'),
                        'script_sig_hex': vin.get('scriptSig', {}).get('hex', ''),
                        'txin_witness': vin.get('txinwitness', [])
                    })

                recipients = []
                for vout in outputs:
                    recipient_address = vout.get('scriptPubKey', {}).get('address', '')
                    value_str = str(vout.get('value', '0'))
                    try:
                        value_dec = Decimal(value_str)
                    except InvalidOperation:
                        value_dec = Decimal('0')

                    if value_dec == 0:
                        continue              

                    recipients.append({
                        'address': recipient_address,
                        'value': value_str
                    })

                sender_addrs = _resolve_sender_addresses(vin_list, host, port, auth_header, tx_cache)
                sender_str = ', '.join(sender_addrs) if sender_addrs else (
                    'coinbase' if any(v.get('coinbase') for v in vin_list) else 'unknown'
                )

                confirmed_txs.append({
                    'txid': tx.get('txid'),
                    'blockheight': tx.get('blockheight'),
                    'confirmations': confirmations,
                    'time': datetime.fromtimestamp(tx.get('time')).strftime('%Y-%m-%d %H:%M:%S'),
                    'inputs': inputs,
                    'recipients': recipients,
                    'size': tx.get('size'),
                    'weight': tx.get('weight'),
                    'version': tx.get('version'),
                    'locktime': tx.get('locktime'),
                    'sender': sender_str,
                    'received_outputs': tx_groups.get(txid, [])
                })

    confirmed_txs.sort(key=_normalize_tx_for_sorting, reverse=True)
    latest_confirmed = confirmed_txs[:limit]

    return {
        'success': True,
        'data': {
            'address': address,
            'total_balance': total_balance,
            'utxo_count': len(unspents),
            'confirmed_transactions_found': len(confirmed_txs),
            'transactions': latest_confirmed,
            'raw_unspents': unspents
        }
    }


################
# Check Messages
################
TX_CACHE = {}
BLOCK_CACHE = {}
VIN_ADDRESS_CACHE = {}


def clear_caches():
    TX_CACHE.clear()
    BLOCK_CACHE.clear()
    VIN_ADDRESS_CACHE.clear()


atexit.register(clear_caches)


def _to_dict(value, default=None):
    default = {} if default is None else default
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            v = json.loads(value)
            if isinstance(v, dict):
                return v
        except Exception:
            pass
    return default


def _error_resp(msg):
    return {"success": False, "data": msg}


def _addresses_in_tx(tx):
    result = set()

    def recurse(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k == "address" and isinstance(v, str):
                    result.add(v)
                recurse(v)
        elif isinstance(obj, list):
            for item in obj:
                recurse(item)

    recurse(tx)
    return result


def _get_sender(tx, host, port, auth_header):
    if not tx.get("vin") or not isinstance(tx.get("vin"), list):
        return "—"

    vin = tx["vin"][0]
    if not isinstance(vin, dict) or "txid" not in vin or "vout" not in vin:
        return "—"

    if not isinstance(vin["vout"], int):
        return "—"

    key = f"{vin['txid']}:{vin['vout']}"
    if key in VIN_ADDRESS_CACHE:
        return VIN_ADDRESS_CACHE[key]

    sender = "—"
    try:
        resp = _to_dict(
            call_rpc(host, port, auth_header, "getrawtransaction", [vin["txid"], 1]),
            {}
        )
        if resp.get("success") and isinstance(resp.get("data"), dict):
            parent = resp["data"]
            idx = vin["vout"]
            if isinstance(parent.get("vout"), list) and 0 <= idx < len(parent["vout"]):
                parent_vout = parent["vout"][idx]
                if isinstance(parent_vout, dict):
                    spk = parent_vout.get("scriptPubKey")
                    if isinstance(spk, dict):
                        addr = spk.get("address")
                        if isinstance(addr, str) and addr:
                            sender = addr
    except Exception:
        pass

    VIN_ADDRESS_CACHE[key] = sender
    return sender


def fetch_latest_opreturn_messages(host, port, auth_header, address, limit=30, scan_range=288):
    try:
        resp = _to_dict(
            call_rpc(host, port, auth_header, "getblockcount", []),
            _error_resp("Cannot get blockcount")
        )
        if not resp.get("success"):
            return resp

        current_height = resp.get("data")
        if not isinstance(current_height, int):
            return _error_resp(f"Invalid block count: {type(current_height)}")

        start_height = max(0, current_height - scan_range)
        messages = []

        for height in range(current_height, start_height - 1, -1):
            if len(messages) >= limit:
                break

            resp = _to_dict(
                call_rpc(host, port, auth_header, "getblockhash", [height]),
                {}
            )
            block_hash_val = resp.get("data")
            if not block_hash_val:
                continue

            if block_hash_val in BLOCK_CACHE:
                block_data = BLOCK_CACHE[block_hash_val]
            else:
                resp = _to_dict(
                    call_rpc(host, port, auth_header, "getblock", [block_hash_val, 1]),
                    {}
                )
                if not resp.get("success"):
                    continue
                block_data = resp.get("data", {})
                if not isinstance(block_data, dict):
                    continue
                BLOCK_CACHE[block_hash_val] = block_data

            for txid in block_data.get("tx", []):
                if txid in TX_CACHE:
                    tx = TX_CACHE[txid]
                else:
                    resp = _to_dict(
                        call_rpc(host, port, auth_header, "getrawtransaction", [txid, 1]),
                        {}
                    )
                    if not resp.get("success"):
                        continue
                    tx = resp.get("data", {})
                    if not isinstance(tx, dict):
                        continue
                    TX_CACHE[txid] = tx

                if address not in _addresses_in_tx(tx):
                    continue

                sender = _get_sender(tx, host, port, auth_header)

                for vout in tx.get("vout", []):
                    if not isinstance(vout, dict):
                        continue

                    spk = vout.get("scriptPubKey")
                    if isinstance(spk, dict):
                        hex_str = str(spk.get("hex", ""))
                    elif isinstance(spk, str):
                        hex_str = spk
                    else:
                        hex_str = ""

                    if hex_str.startswith("6a"):
                        payload = hex_str[2:]

                        if not payload:
                            display = "(пусто)"
                        elif len(payload) % 2 != 0:
                            display = f"odd-hex: {payload[:64]}"
                        else:
                            try:
                                raw_bytes = bytes.fromhex(payload)
                                text = raw_bytes.decode("utf-8", errors="replace")

                                while text and ord(text[0]) < 32:
                                    text = text[1:]

                                if text and any(32 <= ord(c) <= 126 for c in text):
                                    display = text.strip()
                                else:
                                    display = f"hex: {payload[:64]}{'...' if len(payload) > 64 else ''}"
                            except Exception as e:
                                display = f"err: {e} | hex: {payload[:40]}"

                        raw_time = tx.get("time")
                        try:
                            timestamp = (
                                datetime.fromtimestamp(raw_time).strftime("%Y-%m-%d %H:%M:%S")
                                if raw_time else "N/A"
                            )
                        except Exception:
                            timestamp = "N/A"

                        messages.append({
                            "txid": txid,
                            "timestamp": timestamp,
                            "sender": sender,
                            "message": display,
                        })

        return {
            "success": True,
            "data": {
                "address": address,
                "opreturn_count": len(messages),
                "messages": messages[:limit],
            },
        }

    except Exception as e:
        return _error_resp(f"Exception: {e}")


def safe_get(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return default


def rpc_get_transaction_details(host, port, auth_header, txid):
    if not isinstance(txid, str):
        return _error_resp('TXID must be a string.')
    txid = txid.strip()
    if len(txid) != 64 or not re.fullmatch(r'[0-9a-fA-F]+', txid):
        return _error_resp('TXID must be a valid 64-character hex string.')

    try:
        raw = call_rpc(host=host, port=port, auth_header=auth_header, method='getrawtransaction', params=[txid, True])
    except Exception as e:
        return _error_resp(f'RPC call "getrawtransaction" failed: {e}')

    resp = _to_dict(raw, _error_resp('Invalid response from call_rpc'))

    if not safe_get(resp, 'success'):
        return resp

    tx_data = safe_get(resp, 'data')
    if tx_data is None:
        return _error_resp('No transaction data returned.')

    return {'success': True, 'data': tx_data}


def rpc_scan_address_opreturn_utxos(host, port, auth_header, address):
    try:
        raw = call_rpc(
            host=host, port=port, auth_header=auth_header,
            method='scantxoutset', params=['start', [f'addr({address})']]
        )
    except Exception as e:
        return _error_resp(f'RPC call "scantxoutset" failed: {e}')

    resp = _to_dict(raw, _error_resp('Invalid response from call_rpc'))

    if not safe_get(resp, 'success'):
        return resp

    data = safe_get(resp, 'data')
    if data is None:
        return _error_resp('Missing "data" in scantxoutset response')

    result = _to_dict(data, {}) 

    if not safe_get(result, 'success'):
        error_obj = safe_get(result, 'error')
        if isinstance(error_obj, dict):
            err_msg = safe_get(error_obj, 'message', 'Unknown scantxoutset error')
        else:
            err_msg = str(error_obj) if error_obj is not None else 'Unknown scantxoutset error'
        return _error_resp(err_msg)

    unspents = safe_get(result, 'unspents', [])
    if not isinstance(unspents, list):
        unspents = []

    opreturn_utxos = []
    for u in unspents:
        if not isinstance(u, dict):
            continue
        script_pub_key = u.get('scriptPubKey')
        if isinstance(script_pub_key, str):
            hex_str = script_pub_key
        elif isinstance(script_pub_key, dict):
            hex_str = str(safe_get(script_pub_key, 'hex', ''))
        else:
            hex_str = ''

        if hex_str.startswith('6a'):
            opreturn_utxos.append(u)

    return {
        'success': True,
        'data': {
            'opreturn_utxos': opreturn_utxos,
            'total_count': len(opreturn_utxos),
        }
    }

  
######
# Send
######
COIN = Decimal("1.00000000")
SATOSHI = Decimal("0.00000001")
DUST_LIMIT_BTC = Decimal("0.00000546")
TAPROOT_DUST_BTC = Decimal("0.00000546")
TAP_VERSION_BYTES = {"testnet": b"\xef"}
COMPRESSION_FLAG = b"\x01"
CONFIRMATION_TIMEOUT_S = 600


def sats_to_btc(sats) -> Decimal:
    return Decimal(str(sats)) / Decimal("100_000_000")


def as_rpc_amount(v) -> str:
    if not isinstance(v, Decimal):
        v = Decimal(str(v))
    return str(v.quantize(SATOSHI, rounding=ROUND_DOWN))


def _base58check(data: bytes) -> str:
    alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    num = int.from_bytes(data, "big")
    digits = []
    while num:
        num, rem = divmod(num, 58)
        digits.append(alphabet[rem])
    leading_zeros = len(data) - len(data.lstrip(b"\x00"))
    return "1" * leading_zeros + "".join(reversed(digits))


def hex_to_tap(private_key_hex: str, network: str = "testnet",
               compressed: bool = True) -> dict:
    try:
        key_bytes = bytes.fromhex(private_key_hex)
    except ValueError:
        return {"Success": False, "Error": "Private key is not valid hex"}
    if len(key_bytes) != 32:
        return {
            "Success": False,
            "Error": "Private key must be exactly 64 characters."
        }
    if network not in TAP_VERSION_BYTES:
        return {"success": False, "error": f"unsupported network: {network}"}

    payload = TAP_VERSION_BYTES[network] + key_bytes + (
        COMPRESSION_FLAG if compressed else b"")
    checksum = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    return {"success": True, "tap": _base58check(payload + checksum)}


def _select_utxos(host: str, port: int, auth_header: str, sender_address: str,
                  amount_btc: Decimal, miner_fee: Decimal) -> tuple:
    resp = call_rpc(host, port, auth_header, "scantxoutset",
                    ["start", [f"addr({sender_address})"]])
    if not resp["success"]:
        raise RuntimeError(resp.get("error", "scantxoutset failed"))

    unspents = (resp["result"] or {}).get("unspents", [])

    unspents = sorted(
        unspents,
        key=lambda u: Decimal(str(u["amount"])),
        reverse=True
    )

    target_btc = amount_btc + miner_fee + TAPROOT_DUST_BTC

    selected = []
    total_btc = Decimal("0")

    for u in unspents:
        selected.append({"txid": u["txid"], "vout": u["vout"]})
        total_btc += Decimal(str(u["amount"]))
        if total_btc >= target_btc:
            break

    if total_btc < target_btc:
        raise RuntimeError(
            f"Insufficient funds: {as_rpc_amount(total_btc)} BTC, "
            f"need at least {as_rpc_amount(target_btc)} BTC")

    return selected, total_btc


def _calculate_change(total_btc: Decimal, amount_btc: Decimal,
                      miner_fee: Decimal) -> Decimal:
    return total_btc - amount_btc - miner_fee


def _build_outputs(sender_address, recipient_address, amount_btc,
                   miner_fee, change_btc, op_return_message=None):
    outputs = []

    if change_btc >= SATOSHI:
        outputs.append({sender_address: as_rpc_amount(change_btc)})

    outputs.append({recipient_address: as_rpc_amount(amount_btc)})

    if op_return_message is not None:
        if isinstance(op_return_message, str):
            op_return_message = op_return_message.encode("utf-8")
        outputs.append({"data": op_return_message.hex()})

    return {"outputs": outputs}


def sign_and_send_taproot_keypath(host, port, auth_header, sender_address,
                                  recipient_address, amount_btc, miner_fee,
                                  private_key_tap, op_return_message=None):
    def _extract(resp, step):
        if not resp.get("success"):
            msg = resp.get("error") or resp.get("data") or resp
            return None, {
                "success": False,
                "error": f"{step} failed: {msg}"
            }
        if "result" not in resp:
            return None, {
                "success": False,
                "error": (f"{step}: RPC response has no 'result' field. "
                          f"Full response: {resp}")
            }
        return resp["result"], None

    try:
        amount_btc = Decimal(str(amount_btc))
        miner_fee = Decimal(str(miner_fee))

        utxos, total_btc = _select_utxos(host, port, auth_header, sender_address,
                                         amount_btc, miner_fee)
        if not utxos:
            return {
                "success": False,
                "error": "No valid UTXOs found for sender address"
            }

        change_btc = _calculate_change(total_btc, amount_btc, miner_fee)
        if Decimal("0") < change_btc < DUST_LIMIT_BTC:
            miner_fee += change_btc
            change_btc = Decimal("0")

        build = _build_outputs(sender_address, recipient_address, amount_btc,
                               miner_fee, change_btc, op_return_message)

        raw_tx_hex, error = _extract(
            call_rpc(host, port, auth_header, "createrawtransaction",
                     [utxos, build["outputs"]]),
            "createrawtransaction")
        if error:
            return error

        signed, error = _extract(
            call_rpc(host, port, auth_header, "signrawtransactionwithkey",
                     [raw_tx_hex, [private_key_tap]]),
            "signrawtransactionwithkey")
        if error:
            return error

        if not signed.get("complete"):
            return {
                "success": False,
                "error": "Signing Incomplete: wrong private key. Click the 'Final Check' button to continue."
            }

        signed_hex = signed["hex"]

        checks, error = _extract(
            call_rpc(host, port, auth_header, "testmempoolaccept",
                     [[signed_hex]]),
            "testmempoolaccept")
        if error:
            return error

        check = (checks or [{}])[0]
        if not check.get("allowed", False):
            return {
                "success": False,
                "error": "Increase miner's fee. Also, enter sender, recipient, amount, and click the 'Pre-Check' button."
            }

        txid, error = _extract(
            call_rpc(host, port, auth_header, "sendrawtransaction", [signed_hex]),
            "sendrawtransaction")
        if error:
            return error

        return {
            "success": True,
            "data": {"Transaction ID": txid}
        }

    except Exception as e:
        '''
        return {
            "success": False,
            "error": f"Unexpected error: {type(e).__name__}: {str(e)}"
        }
        '''
        import logging
        logging.exception("Unexpected error in sign_and_send_taproot_keypath")
        return {
            "success": False,
            "error": f"Unexpected error: {type(e).__name__}: {str(e)}"
        }
# AGPL-3.0 License. Copyright © 2026 Ellen Red


import json
import urllib.request
import urllib.error
import re
from decimal import Decimal, InvalidOperation, ROUND_DOWN
from typing import Any, Dict, List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import hashlib
import atexit


def call_rpc(
    host: str,
    port: int,
    auth_header: str,
    method: str,
    params: Optional[List[Any]] = None,
) -> Dict[str, Any]:

    url = f'http://{host}:{port}'
    headers = {
        'Content-Type': 'application/json',
        'User-Agent': 'python-explorer-client/2026-secure',
        'Authorization': auth_header,
    }

    payload = {
        'jsonrpc': '2.0',
        'id': 'explorer-call',
        'method': method,
        'params': params if params is not None else []
    }
    json_data = json.dumps(payload).encode('utf-8')

    req = urllib.request.Request(url, data=json_data, headers=headers, method='POST')

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            raw_data = response.read()

            if len(raw_data) == 0:
                return {
                    'success': False,
                    'data': 'Empty response from RPC server.',
                    'error_code': None
                }

            text_data = raw_data.decode('utf-8', errors='strict')
            result = json.loads(text_data)

            if not isinstance(result, dict):
                return {
                    'success': False,
                    'data': 'Unexpected response format from RPC server.',
                    'error_code': None
                }

            if 'error' in result and result['error'] is not None:
                err = result['error']

                if isinstance(err, dict):
                    code = err.get('code')
                    message = err.get('message', 'Unknown RPC error')
                    data_payload = err.get('data')

                    if code == -5:
                        final_msg = f'RPC Validation Error (-5): {message}'

                        return {
                            'success': False,
                            'data': final_msg,
                            'error_code': -5,
                            'raw_error': err
                        }

                    else:
                        return {
                            'success': False,
                            'data': f'RPC Error ({code}): {message}',
                            'error_code': code,
                            'raw_error': err
                        }
                else:
                    return {
                        'success': False,
                        'data': f'RPC Error: {str(err)}',
                        'error_code': None
                    }

            if 'result' not in result:
                return {
                    'success': False,
                    'data': 'Missing "result" field in the RPC response.',
                    'error_code': None
                }

            return {
                'success': True,
                'result': result['result'],
                'data': result['result'],
                'error_code': None
            }

    except urllib.error.HTTPError as e:
        reason = e.reason if e.reason else 'Unknown HTTP error'
        return {
            'success': False,
            'data': f'HTTP Error {e.code}: {reason}',
            'error_code': e.code
        }

    except urllib.error.URLError as e:
        reason_str = str(e.reason) if e.reason else 'Unknown connection issue'
        if 'Connection refused' in reason_str or 'ECONNREFUSED' in reason_str:
            return {
                'success': False,
                'data': 'Unable to Connect: Is bitcoind running and configured for localhost?',
                'error_code': 'ECONNREFUSED'
            }
        return {
            'success': False,
            'data': 'Failed to connect to RPC service.',
            'error_code': 'CONNECTION_FAILED'
        }

    except json.JSONDecodeError:
        return {
            'success': False,
            'data': 'Invalid JSON received from RPC server.',
            'error_code': 'JSON_DECODE_ERROR'
        }

    except Exception as e:
        return {
            'success': False,
            'data': f'An unexpected error occurred: {str(e)}',
            'error_code': 'UNEXPECTED'
        }


#################
# Blockchain Info
#################
def node_connection(host, port, auth_header) -> Dict[str, Any]:
    resp = call_rpc(host, port, auth_header, 'getblockchaininfo')
    if not resp['success']:
        return resp
    return {
        'success': True,
        'data': f'Connection Status: successfully connected to Bitcoin Testnet4 node.'
    }

def node_sync(host, port, auth_header) -> Dict[str, Any]:
    try:
        resp = call_rpc(host, port, auth_header, 'getblockchaininfo')
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'is_synced': None,
        }

    if not resp.get('success'):
        return resp

    data = resp.get('data', {})
    if not isinstance(data, dict):
        return {
            'success': False,
            'error': 'Unexpected response format: "data" is not a dict',
            'is_synced': None,
        }

    initial_block_download: Optional[bool] = data.get('initialblockdownload')
    is_synced = initial_block_download is False
    status_code = (
        'SYNCED' if is_synced
        else 'DOWNLOADING' if initial_block_download is True
        else 'UNKNOWN'
    )

    return {
        'success': True,
        'is_synced': is_synced,
        'status_code': status_code,
        'sync_details': {
            'initialblockdownload': initial_block_download,
        },
    }


####################
# Address Validation
####################
def validate_address(host, port,auth_header, address):
    resp = call_rpc(host, port, auth_header, 'validateaddress', [address])

    if not resp['success']:
        return resp

    result = resp['data']

    is_valid = result.get('isvalid', False)

    if not is_valid:
        return {
            'success': False,
            'data': f'Only Bitcoin Testnet4 Taproot (Bech32m) Addresses are allowed. Example: tb1p0vu3rdh27s80qkzw8sy5tcu3zshz4ljtsvmk66zx6467kvw54dhsnhnwsy'
        }

    is_witness = result.get('iswitness', False)
    witness_version = result.get('witness_version')
    witness_program = result.get('witness_program', '')

    if not is_witness:
        return {
            'success': False,
            'data': (
                f'Only Bitcoin Testnet4 Taproot (Bech32m) Addresses are allowed. Starts with "tb1p", alphanumeric, small letters, 64 charcters only. Example: tb1p0vu3rdh27s80qkzw8sy5tcu3zshz4ljtsvmk66zx6467kvw54dhsnhnwsy'
            )
        }

    if witness_version != 1:
        return {
            'success': False,
            'data': (
                 f'Only Bitcoin Testnet4 Taproot (Bech32m) Addresses are allowed. Starts with "tb1p", alphanumeric, small letters, 64 charcters only.  Example: tb1p0vu3rdh27s80qkzw8sy5tcu3zshz4ljtsvmk66zx6467kvw54dhsnhnwsy'
            )
        }

    if len(witness_program) != 64:
        return {
            'success': False,
            'data': (
                f'Only Bitcoin Testnet4 Taproot (Bech32m) Addresses are allowed. Starts with "tb1p", alphanumeric, small letters, 64 charcters only.  Example: tb1p0vu3rdh27s80qkzw8sy5tcu3zshz4ljtsvmk66zx6467kvw54dhsnhnwsy'
            )
        }

    if not address.lower().startswith('tb1p'):
        return {
            'success': False,
            'data': (
                f'Only Bitcoin Testnet4 Taproot (Bech32m) Addresses are allowed. Starts with "tb1p", alphanumeric, small letters, 64 charcters only.  Example: tb1p0vu3rdh27s80qkzw8sy5tcu3zshz4ljtsvmk66zx6467kvw54dhsnhnwsy'
            )
        }

    formatted_json = json.dumps(result, indent=4, separators=(',', ': '))

    return {
        'success': True,
        'data': (
            f'Address Validation Result:\n'
            f'Address: {address}\n'
            f'Valid: {is_valid}\n'
            f'SegWit: {is_witness}\n'
            f'Witness Version: {witness_version} (Taproot)\n'
            f'Witness Program: {witness_program}\n'
            f'ScriptPubKey: {result.get("scriptPubKey", "")}\n\n'
            f'Full validateaddress response:\n{formatted_json}\n'
        )
    }


####################
# Check Balance & TX
####################
def rpc_scan_address_utxos(host, port, auth_header, address):
    try:
        resp = call_rpc(
            host=host, port=port, auth_header=auth_header,
            method='scantxoutset', params=['start', [f"addr({address})"]]
        )
    except Exception as e:
        return {'success': False, 'data': f'RPC call "scantxoutset" failed: {e}'}

    if not resp.get('success'):
        return resp

    result = resp.get('data', {})
    if not result.get('success'):
        err_msg = result.get('error', {}).get('message', 'Unknown scantxoutset error')
        return {'success': False, 'data': err_msg}

    raw_unspents = result.get('unspents', [])
    unspents = []
    total_balance = Decimal('0')

    for u in raw_unspents:
        try:
            amount = Decimal(str(u.get('amount', '0')))
        except InvalidOperation:
            continue  

        if amount == 0:
            continue  

        unspents.append(u)
        total_balance += amount

    return {
        'success': True,
        'data': {
            'unspents': unspents,
            'total_balance': total_balance,
        }
    }


def rpc_get_transaction_details(host, port, auth_header, txid):
    if not isinstance(txid, str):
        return {'success': False, 'data': 'TXID must be a string.'}

    txid = txid.strip()
    if len(txid) != 64 or not re.fullmatch(r'[0-9a-fA-F]+', txid):
        return {'success': False, 'data': 'TXID must be a valid 64-character hex string.'}

    try:
        resp = call_rpc(
            host=host, port=port, auth_header=auth_header,
            method='getrawtransaction', params=[txid, True]
        )
    except Exception as e:
        return {'success': False, 'data': f'RPC call "getrawtransaction" failed: {e}'}

    if not resp.get('success'):
        return resp

    tx_data = resp.get('data')
    if tx_data is None:
        return {'success': False, 'data': 'No transaction data returned.'}

    return {'success': True, 'data': tx_data}


def _normalize_tx_for_sorting(tx: Dict[str, Any]) -> int:
    block_height = tx.get('blockheight')
    confirmations = tx.get('confirmations', 0)

    if block_height is not None and block_height >= 0:
        return block_height
    elif confirmations > 0:
        return confirmations
    else:
        return 0


def _resolve_sender_addresses(
        vin_list: List[Dict[str, Any]],
        host: str, port: int, auth_header: str,
        tx_cache: Dict[str, Any]) -> List[str]:
    sender_addresses = set()
    resolved = set()

    for vin in vin_list:
        if vin.get('coinbase'):
            continue

        ref_txid = vin.get('txid')
        ref_vout = vin.get('vout')

        if not ref_txid or ref_vout is None:
            continue
        if ref_txid in resolved:
            continue
        resolved.add(ref_txid)

        if ref_txid not in tx_cache:
            tx_res = rpc_get_transaction_details(host, port, auth_header, ref_txid)
            if not tx_res.get('success'):
                continue
            ref_tx = tx_res.get('data')
            if ref_tx is None:
                continue
            tx_cache[ref_txid] = ref_tx

        ref_tx = tx_cache[ref_txid]
        vout_arr = ref_tx.get('vout', [])

        if isinstance(ref_vout, int) and 0 <= ref_vout < len(vout_arr):
            script_pub_key = vout_arr[ref_vout].get('scriptPubKey', {})            

            addrs = []
            if script_pub_key.get('address'):
                addrs.append(script_pub_key['address'])
            if script_pub_key.get('addresses'):
                addrs.extend(script_pub_key['addresses'])
            if addrs:
                sender_addresses.update(addrs)

    return sorted(sender_addresses)


def fetch_latest_balance_transactions(host, port, auth_header, address, limit=30):
    scan_res = rpc_scan_address_utxos(host, port, auth_header, address)
    if not scan_res['success']:
        return scan_res

    scan_data = scan_res['data']
    unspents = scan_data['unspents']
    total_balance = scan_data['total_balance']

    tx_groups: Dict[str, List[Dict[str, Any]]] = {}
    for u in unspents:
        txid = u.get('txid')
        if not txid:
            continue
        tx_groups.setdefault(txid, []).append({
            'vout': u.get('vout'),
            'amount': Decimal(str(u.get('amount', '0')))
        })

    txids = list(tx_groups.keys())
    confirmed_txs: List[Dict[str, Any]] = []
    tx_cache: Dict[str, Any] = {}

    def fetch_tx(txid: str):
        return txid, rpc_get_transaction_details(host, port, auth_header, txid)

    if txids:
        with ThreadPoolExecutor(max_workers=min(10, len(txids))) as executor:
            futures = {executor.submit(fetch_tx, txid): txid for txid in txids}
            for future in as_completed(futures):
                txid, tx_res = future.result()

                if not tx_res['success']:
                    confirmed_txs.append({
                        'txid': txid,
                        'error': tx_res['data'],
                        'inputs': [],
                        'recipients': [],
                        'sender': None,
                        'received_outputs': []
                    })
                    continue

                tx = tx_res['data']
                tx_cache[txid] = tx

                confirmations = tx.get('confirmations', 0)
                vin_list = tx.get('vin', [])
                outputs = tx.get('vout', [])

                inputs = []
                for vin in vin_list:
                    inputs.append({
                        'txid': vin.get('txid'),
                        'vout': vin.get('vout'),
                        'sequence': vin.get('sequence'),
                        'script_sig_hex': vin.get('scriptSig', {}).get('hex', ''),
                        'txin_witness': vin.get('txinwitness', [])
                    })

                recipients = []
                for vout in outputs:
                    recipient_address = vout.get('scriptPubKey', {}).get('address', '')
                    value_str = str(vout.get('value', '0'))
                    try:
                        value_dec = Decimal(value_str)
                    except InvalidOperation:
                        value_dec = Decimal('0')

                    if value_dec == 0:
                        continue              

                    recipients.append({
                        'address': recipient_address,
                        'value': value_str
                    })

                sender_addrs = _resolve_sender_addresses(vin_list, host, port, auth_header, tx_cache)
                sender_str = ', '.join(sender_addrs) if sender_addrs else (
                    'coinbase' if any(v.get('coinbase') for v in vin_list) else 'unknown'
                )

                confirmed_txs.append({
                    'txid': tx.get('txid'),
                    'blockheight': tx.get('blockheight'),
                    'confirmations': confirmations,
                    'time': datetime.fromtimestamp(tx.get('time')).strftime('%Y-%m-%d %H:%M:%S'),
                    'inputs': inputs,
                    'recipients': recipients,
                    'size': tx.get('size'),
                    'weight': tx.get('weight'),
                    'version': tx.get('version'),
                    'locktime': tx.get('locktime'),
                    'sender': sender_str,
                    'received_outputs': tx_groups.get(txid, [])
                })

    confirmed_txs.sort(key=_normalize_tx_for_sorting, reverse=True)
    latest_confirmed = confirmed_txs[:limit]

    return {
        'success': True,
        'data': {
            'address': address,
            'total_balance': total_balance,
            'utxo_count': len(unspents),
            'confirmed_transactions_found': len(confirmed_txs),
            'transactions': latest_confirmed,
            'raw_unspents': unspents
        }
    }


################
# Check Messages
################
TX_CACHE = {}
BLOCK_CACHE = {}
VIN_ADDRESS_CACHE = {}


def clear_caches():
    TX_CACHE.clear()
    BLOCK_CACHE.clear()
    VIN_ADDRESS_CACHE.clear()


atexit.register(clear_caches)


def _to_dict(value, default=None):
    default = {} if default is None else default
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            v = json.loads(value)
            if isinstance(v, dict):
                return v
        except Exception:
            pass
    return default


def _error_resp(msg):
    return {"success": False, "data": msg}


def _addresses_in_tx(tx):
    result = set()

    def recurse(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k == "address" and isinstance(v, str):
                    result.add(v)
                recurse(v)
        elif isinstance(obj, list):
            for item in obj:
                recurse(item)

    recurse(tx)
    return result


def _get_sender(tx, host, port, auth_header):
    if not tx.get("vin") or not isinstance(tx.get("vin"), list):
        return "—"

    vin = tx["vin"][0]
    if not isinstance(vin, dict) or "txid" not in vin or "vout" not in vin:
        return "—"

    if not isinstance(vin["vout"], int):
        return "—"

    key = f"{vin['txid']}:{vin['vout']}"
    if key in VIN_ADDRESS_CACHE:
        return VIN_ADDRESS_CACHE[key]

    sender = "—"
    try:
        resp = _to_dict(
            call_rpc(host, port, auth_header, "getrawtransaction", [vin["txid"], 1]),
            {}
        )
        if resp.get("success") and isinstance(resp.get("data"), dict):
            parent = resp["data"]
            idx = vin["vout"]
            if isinstance(parent.get("vout"), list) and 0 <= idx < len(parent["vout"]):
                parent_vout = parent["vout"][idx]
                if isinstance(parent_vout, dict):
                    spk = parent_vout.get("scriptPubKey")
                    if isinstance(spk, dict):
                        addr = spk.get("address")
                        if isinstance(addr, str) and addr:
                            sender = addr
    except Exception:
        pass

    VIN_ADDRESS_CACHE[key] = sender
    return sender


def fetch_latest_opreturn_messages(host, port, auth_header, address, limit=30, scan_range=288):
    try:
        resp = _to_dict(
            call_rpc(host, port, auth_header, "getblockcount", []),
            _error_resp("Cannot get blockcount")
        )
        if not resp.get("success"):
            return resp

        current_height = resp.get("data")
        if not isinstance(current_height, int):
            return _error_resp(f"Invalid block count: {type(current_height)}")

        start_height = max(0, current_height - scan_range)
        messages = []

        for height in range(current_height, start_height - 1, -1):
            if len(messages) >= limit:
                break

            resp = _to_dict(
                call_rpc(host, port, auth_header, "getblockhash", [height]),
                {}
            )
            block_hash_val = resp.get("data")
            if not block_hash_val:
                continue

            if block_hash_val in BLOCK_CACHE:
                block_data = BLOCK_CACHE[block_hash_val]
            else:
                resp = _to_dict(
                    call_rpc(host, port, auth_header, "getblock", [block_hash_val, 1]),
                    {}
                )
                if not resp.get("success"):
                    continue
                block_data = resp.get("data", {})
                if not isinstance(block_data, dict):
                    continue
                BLOCK_CACHE[block_hash_val] = block_data

            for txid in block_data.get("tx", []):
                if txid in TX_CACHE:
                    tx = TX_CACHE[txid]
                else:
                    resp = _to_dict(
                        call_rpc(host, port, auth_header, "getrawtransaction", [txid, 1]),
                        {}
                    )
                    if not resp.get("success"):
                        continue
                    tx = resp.get("data", {})
                    if not isinstance(tx, dict):
                        continue
                    TX_CACHE[txid] = tx

                if address not in _addresses_in_tx(tx):
                    continue

                sender = _get_sender(tx, host, port, auth_header)

                for vout in tx.get("vout", []):
                    if not isinstance(vout, dict):
                        continue

                    spk = vout.get("scriptPubKey")
                    if isinstance(spk, dict):
                        hex_str = str(spk.get("hex", ""))
                    elif isinstance(spk, str):
                        hex_str = spk
                    else:
                        hex_str = ""

                    if hex_str.startswith("6a"):
                        payload = hex_str[2:]

                        if not payload:
                            display = "(пусто)"
                        elif len(payload) % 2 != 0:
                            display = f"odd-hex: {payload[:64]}"
                        else:
                            try:
                                raw_bytes = bytes.fromhex(payload)
                                text = raw_bytes.decode("utf-8", errors="replace")

                                while text and ord(text[0]) < 32:
                                    text = text[1:]

                                if text and any(32 <= ord(c) <= 126 for c in text):
                                    display = text.strip()
                                else:
                                    display = f"hex: {payload[:64]}{'...' if len(payload) > 64 else ''}"
                            except Exception as e:
                                display = f"err: {e} | hex: {payload[:40]}"

                        raw_time = tx.get("time")
                        try:
                            timestamp = (
                                datetime.fromtimestamp(raw_time).strftime("%Y-%m-%d %H:%M:%S")
                                if raw_time else "N/A"
                            )
                        except Exception:
                            timestamp = "N/A"

                        messages.append({
                            "txid": txid,
                            "timestamp": timestamp,
                            "sender": sender,
                            "message": display,
                        })

        return {
            "success": True,
            "data": {
                "address": address,
                "opreturn_count": len(messages),
                "messages": messages[:limit],
            },
        }

    except Exception as e:
        return _error_resp(f"Exception: {e}")


def safe_get(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return default


def rpc_get_transaction_details(host, port, auth_header, txid):
    if not isinstance(txid, str):
        return _error_resp('TXID must be a string.')
    txid = txid.strip()
    if len(txid) != 64 or not re.fullmatch(r'[0-9a-fA-F]+', txid):
        return _error_resp('TXID must be a valid 64-character hex string.')

    try:
        raw = call_rpc(host=host, port=port, auth_header=auth_header, method='getrawtransaction', params=[txid, True])
    except Exception as e:
        return _error_resp(f'RPC call "getrawtransaction" failed: {e}')

    resp = _to_dict(raw, _error_resp('Invalid response from call_rpc'))

    if not safe_get(resp, 'success'):
        return resp

    tx_data = safe_get(resp, 'data')
    if tx_data is None:
        return _error_resp('No transaction data returned.')

    return {'success': True, 'data': tx_data}


def rpc_scan_address_opreturn_utxos(host, port, auth_header, address):
    try:
        raw = call_rpc(
            host=host, port=port, auth_header=auth_header,
            method='scantxoutset', params=['start', [f'addr({address})']]
        )
    except Exception as e:
        return _error_resp(f'RPC call "scantxoutset" failed: {e}')

    resp = _to_dict(raw, _error_resp('Invalid response from call_rpc'))

    if not safe_get(resp, 'success'):
        return resp

    data = safe_get(resp, 'data')
    if data is None:
        return _error_resp('Missing "data" in scantxoutset response')

    result = _to_dict(data, {}) 

    if not safe_get(result, 'success'):
        error_obj = safe_get(result, 'error')
        if isinstance(error_obj, dict):
            err_msg = safe_get(error_obj, 'message', 'Unknown scantxoutset error')
        else:
            err_msg = str(error_obj) if error_obj is not None else 'Unknown scantxoutset error'
        return _error_resp(err_msg)

    unspents = safe_get(result, 'unspents', [])
    if not isinstance(unspents, list):
        unspents = []

    opreturn_utxos = []
    for u in unspents:
        if not isinstance(u, dict):
            continue
        script_pub_key = u.get('scriptPubKey')
        if isinstance(script_pub_key, str):
            hex_str = script_pub_key
        elif isinstance(script_pub_key, dict):
            hex_str = str(safe_get(script_pub_key, 'hex', ''))
        else:
            hex_str = ''

        if hex_str.startswith('6a'):
            opreturn_utxos.append(u)

    return {
        'success': True,
        'data': {
            'opreturn_utxos': opreturn_utxos,
            'total_count': len(opreturn_utxos),
        }
    }

  
######
# Send
######
COIN = Decimal("1.00000000")
SATOSHI = Decimal("0.00000001")
DUST_LIMIT_BTC = Decimal("0.00000546")
TAPROOT_DUST_BTC = Decimal("0.00000546")
TAP_VERSION_BYTES = {"testnet": b"\xef"}
COMPRESSION_FLAG = b"\x01"
CONFIRMATION_TIMEOUT_S = 600


def sats_to_btc(sats) -> Decimal:
    return Decimal(str(sats)) / Decimal("100_000_000")


def as_rpc_amount(v) -> str:
    if not isinstance(v, Decimal):
        v = Decimal(str(v))
    return str(v.quantize(SATOSHI, rounding=ROUND_DOWN))


def _base58check(data: bytes) -> str:
    alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    num = int.from_bytes(data, "big")
    digits = []
    while num:
        num, rem = divmod(num, 58)
        digits.append(alphabet[rem])
    leading_zeros = len(data) - len(data.lstrip(b"\x00"))
    return "1" * leading_zeros + "".join(reversed(digits))


def hex_to_tap(private_key_hex: str, network: str = "testnet",
               compressed: bool = True) -> dict:
    try:
        key_bytes = bytes.fromhex(private_key_hex)
    except ValueError:
        return {"Success": False, "Error": "Private key is not valid hex"}
    if len(key_bytes) != 32:
        return {
            "Success": False,
            "Error": "Private key must be exactly 64 characters."
        }
    if network not in TAP_VERSION_BYTES:
        return {"success": False, "error": f"unsupported network: {network}"}

    payload = TAP_VERSION_BYTES[network] + key_bytes + (
        COMPRESSION_FLAG if compressed else b"")
    checksum = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    return {"success": True, "tap": _base58check(payload + checksum)}


def _select_utxos(host: str, port: int, auth_header: str, sender_address: str,
                  amount_btc: Decimal, miner_fee: Decimal) -> tuple:
    resp = call_rpc(host, port, auth_header, "scantxoutset",
                    ["start", [f"addr({sender_address})"]])
    if not resp["success"]:
        raise RuntimeError(resp.get("error", "scantxoutset failed"))

    unspents = (resp["result"] or {}).get("unspents", [])

    unspents = sorted(
        unspents,
        key=lambda u: Decimal(str(u["amount"])),
        reverse=True
    )

    target_btc = amount_btc + miner_fee + TAPROOT_DUST_BTC

    selected = []
    total_btc = Decimal("0")

    for u in unspents:
        selected.append({"txid": u["txid"], "vout": u["vout"]})
        total_btc += Decimal(str(u["amount"]))
        if total_btc >= target_btc:
            break

    if total_btc < target_btc:
        raise RuntimeError(
            f"Insufficient funds: {as_rpc_amount(total_btc)} BTC, "
            f"need at least {as_rpc_amount(target_btc)} BTC")

    return selected, total_btc


def _calculate_change(total_btc: Decimal, amount_btc: Decimal,
                      miner_fee: Decimal) -> Decimal:
    return total_btc - amount_btc - miner_fee


def _build_outputs(sender_address, recipient_address, amount_btc,
                   miner_fee, change_btc, op_return_message=None):
    outputs = []

    if change_btc >= SATOSHI:
        outputs.append({sender_address: as_rpc_amount(change_btc)})

    outputs.append({recipient_address: as_rpc_amount(amount_btc)})

    if op_return_message is not None:
        if isinstance(op_return_message, str):
            op_return_message = op_return_message.encode("utf-8")
        outputs.append({"data": op_return_message.hex()})

    return {"outputs": outputs}


def sign_and_send_taproot_keypath(host, port, auth_header, sender_address,
                                  recipient_address, amount_btc, miner_fee,
                                  private_key_tap, op_return_message=None):
    def _extract(resp, step):
        if not resp.get("success"):
            msg = resp.get("error") or resp.get("data") or resp
            return None, {
                "success": False,
                "error": f"{step} failed: {msg}"
            }
        if "result" not in resp:
            return None, {
                "success": False,
                "error": (f"{step}: RPC response has no 'result' field. "
                          f"Full response: {resp}")
            }
        return resp["result"], None

    try:
        amount_btc = Decimal(str(amount_btc))
        miner_fee = Decimal(str(miner_fee))

        utxos, total_btc = _select_utxos(host, port, auth_header, sender_address,
                                         amount_btc, miner_fee)
        if not utxos:
            return {
                "success": False,
                "error": "No valid UTXOs found for sender address"
            }

        change_btc = _calculate_change(total_btc, amount_btc, miner_fee)
        if Decimal("0") < change_btc < DUST_LIMIT_BTC:
            miner_fee += change_btc
            change_btc = Decimal("0")

        build = _build_outputs(sender_address, recipient_address, amount_btc,
                               miner_fee, change_btc, op_return_message)

        raw_tx_hex, error = _extract(
            call_rpc(host, port, auth_header, "createrawtransaction",
                     [utxos, build["outputs"]]),
            "createrawtransaction")
        if error:
            return error

        signed, error = _extract(
            call_rpc(host, port, auth_header, "signrawtransactionwithkey",
                     [raw_tx_hex, [private_key_tap]]),
            "signrawtransactionwithkey")
        if error:
            return error

        if not signed.get("complete"):
            return {
                "success": False,
                "error": "Signing Incomplete: wrong private key. Click the 'Final Check' button to continue."
            }

        signed_hex = signed["hex"]

        checks, error = _extract(
            call_rpc(host, port, auth_header, "testmempoolaccept",
                     [[signed_hex]]),
            "testmempoolaccept")
        if error:
            return error

        check = (checks or [{}])[0]
        if not check.get("allowed", False):
            return {
                "success": False,
                "error": "Increase miner's fee. Also, enter sender, recipient, amount, and click the 'Pre-Check' button."
            }

        txid, error = _extract(
            call_rpc(host, port, auth_header, "sendrawtransaction", [signed_hex]),
            "sendrawtransaction")
        if error:
            return error

        return {
            "success": True,
            "data": {"Transaction ID": txid}
        }

    except Exception as e:
        '''
        return {
            "success": False,
            "error": f"Unexpected error: {type(e).__name__}: {str(e)}"
        }
        '''
        import logging
        logging.exception("Unexpected error in sign_and_send_taproot_keypath")
        return {
            "success": False,
            "error": f"Unexpected error: {type(e).__name__}: {str(e)}"
        }
