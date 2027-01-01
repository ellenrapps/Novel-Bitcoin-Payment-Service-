# Copyright © 2027 Ellen Red. All rights reserved.

import tkinter as tk
from tkinter import scrolledtext
import threading
import os
import sys
import base64
import master_key
import rpc_calls
import cleaner
from decimal import Decimal

class Home():
    def __init__(self, root):
        self.root = root
        self.check_default_text = "Enter Address"       
        self.rpc_host = "127.0.0.1"
        self.rpc_port = 48332
        self.explorer_log_user = None 
        self.explorer_log_pass = None
        self.explorer_check_address_ent = None
        self.rpc_username = None
        self.rpc_auth_header = None
        self.explorer_textbox = None
        self.content_key_address = None
        self.create_address_key_text = None
        self.sender_address_text = "Sender"
        self.recipient_address_text = "Recipient"
        self.recipient_amount_text = "Amount" 
        self.sender_message_text = "Message"        
        self.sender_address_ent = None
        self.recipient_address_ent = None
        self.send_amount_ent = None
        self.send_message_ent = None
        self.send_final_entry = None
        self.send_textbox_text = ""
        self.root.protocol('WM_DELETE_WINDOW', self.on_close)


        ##############
        # Main Widgets
        ##############
        root.title("Novel Bitcoin Payment Service – Testnet © 2027 Ellen Red")
        root.resizable(False, False)    
        root.config(bg="#414850")
        self.main_win_screen_width = root.winfo_screenwidth()
        self.main_win_screen_height =root.winfo_screenheight()
        self.main_win_window_width = 600 
        self.main_win_window_height = 450
        self.main_win_x = (self.main_win_screen_width // 2) - (self.main_win_window_width  // 2)
        self.main_win_y = (self.main_win_screen_height // 2) - (self.main_win_window_height // 2)
        root.geometry(f"{self.main_win_window_width}x{self.main_win_window_height}+{self.main_win_x}+{self.main_win_y}")
        
        # Main Logo/Buttons Frame
        self.main_logo_buttons_frame = tk.Frame(root, borderwidth=2, bg="#414850")
        self.main_logo_buttons_frame.pack(side="top")

        # Main Home Button
        self.main_home_button = tk.Button(self.main_logo_buttons_frame, command=self.main_home_click, state="disabled", text= "Home", bd=4, bg="#4f697f", width=3, font=("Segoe", 9, "bold"))
        self.main_home_button.grid(row=1, column=2)

        # Main Explorer Button
        self.main_explorer_button = tk.Button(self.main_logo_buttons_frame, command=self.main_explorer_click, text= "Bitcoin Explorer", bd=4, bg="#4f697f", fg="white", width=12, font=("Segoe", 9, "bold"))
        self.main_explorer_button.grid(row=1, column=3)
        
        # Main Address Button
        self.main_gen_address_button = tk.Button(self.main_logo_buttons_frame, command=self.main_gen_address_click, text= "Create Bitcoin Address + Keys", bd=4, bg="#4f697f", fg="white", width=23, font=("Segoe", 9, "bold"))
        self.main_gen_address_button.grid(row=1, column=4)        

        # Main Send Button
        self.main_send_button = tk.Button(self.main_logo_buttons_frame, command=self.main_send_click, state="normal", text= "Pay with Bitcoin", bd=4, bg="#4f697f", fg="white", width=12, font=("Segoe", 9, "bold"))
        self.main_send_button.grid(row=1, column=6)
        
        # Main Reset Button
        self.main_reset_button = tk.Button(self.main_logo_buttons_frame, command=self.reset_app, state="normal", text= "Reset", bd=4, bg="#4f697f", fg="#f7931a", width=3, font=("Segoe", 9, "bold"))
        self.main_reset_button.grid(row=1, column=7)  


        ##############
        # Home Widgets
        ##############
        # Home Outer Frame
        self.home_outer_frame = tk.Frame(root, bg="#414850")
        self.home_outer_frame.pack()
       
        # Home Label1
        self.home_win_label = tk.Label(self.home_outer_frame, bg="#414850", fg="#00BFFF", text="Novel Bitcoin Payment Service\nis\nyour very own Bitcoin Payment Service.", font=("Segoe", 15, "bold italic"))
        self.home_win_label.pack(side="top", pady=100)

        
        ##################
        # Explorer Widgets
        ##################
        # Explorer Outer Frame
        self.explorer_outer_frame = tk.Frame(root, relief=tk.SUNKEN, borderwidth=0, bg="#414850")
        self.explorer_outer_frame.pack()
        self.explorer_outer_frame.pack_forget()

        # Explorer Label Frame 
        self.explorer_frame = tk.Frame(self.explorer_outer_frame, bg="#414850")
        self.explorer_frame.pack(pady=10, side="top")
       
        # Explorer Label
        self.explorer_label = tk.Label(self.explorer_frame, bg="#414850", fg="white", text="B i t c o i n   E x p l o r e r", font=("Segoe", 10, "bold"))
        self.explorer_label.pack(side='left') 
        
        # Explorer Login
        self.explorer_log_frame = tk.Frame(self.explorer_outer_frame, bg="#414850")
        self.explorer_log_frame.pack(padx=3, fill=tk.X)
        self.explorer_log_user = tk.Entry(self.explorer_log_frame, justify="center", bd=2.5, width=23, font=("Arial", 9))
        self.explorer_log_user.insert(0, "Enter Node Username")
        self.explorer_log_user.pack(side=tk.LEFT, padx=(6, 0), pady=(0, 1), fill=tk.BOTH)
        self.explorer_log_user.bind("<FocusIn>", self.user_focus_in)
        self.explorer_log_user.bind("<FocusOut>", self.user_focus_out)
        self.explorer_log_pass = tk.Entry(self.explorer_log_frame, justify="center", bd=2.5, width=23, font=("Arial", 9))
        self.explorer_log_pass.insert(0, "Enter Node Password")
        self.explorer_log_pass.bind("<FocusIn>", self.pass_focus_in)
        self.explorer_log_pass.bind("<FocusOut>", self.pass_focus_out)
        self.explorer_log_pass.pack(side=tk.LEFT, pady=(0, 1), fill=tk.BOTH)
        self.explorer_log_connect_btn = tk.Button(self.explorer_log_frame, bd=2.5, width=30, command=self.connect_click, text="Connect to Local Bitcoin Node", bg="#4f697f", fg="#f7931a", font=("Arial", 9))
        self.explorer_log_connect_btn.pack(side=tk.LEFT, padx=(0, 6), fill=tk.BOTH)
        
        # Explorer Check Balance, Transactions & Messages
        self.explorer_check_frame = tk.Frame(self.explorer_outer_frame, bg="#414850")
        self.explorer_check_frame.pack(padx=3, fill=tk.X)
        self.explorer_check_address_ent = tk.Entry(self.explorer_check_frame, bd=2.5, justify="center", font=("Arial", 9), width=25)
        self.explorer_check_address_ent.insert(0, self.check_default_text)        
        self.explorer_check_address_ent.bind("<FocusIn>", self.bal_tx_focus_in)
        self.explorer_check_address_ent.bind("<FocusOut>", self.bal_tx_focus_out)
        self.explorer_check_address_ent.pack(side=tk.LEFT, padx=(6, 0), fill=tk.BOTH)
        self.explorer_check_address_ent.config(state="disabled")
        self.explorer_check_balance_tx_btn = tk.Button(self.explorer_check_frame, width=31, bd=2.5, state="disabled", text="Check Balance & Transaction Details", command=self.check_balance_clicked, bg="#4f697f", fg="#f7931a", font=("Arial", 9))
        self.explorer_check_balance_tx_btn.pack(side=tk.LEFT, fill=tk.Y)
        self.explorer_check_messages_btn = tk.Button(self.explorer_check_frame, width=17, bd=2.5, state="disabled", text="Check Messages", command=self.messenger_clicked, bg="#4f697f", fg="#f7931a", font=("Arial", 9))
        self.explorer_check_messages_btn.pack(side=tk.LEFT, padx=(0,5), fill=tk.Y)

        # Explorer Sync
        self.explorer_sync_frame = tk.Frame(self.explorer_outer_frame, bg="#414850")
        self.explorer_sync_frame.pack(padx=3, pady=4, fill=tk.X)
        self.explorer_check_sync_btn = tk.Button(self.explorer_sync_frame, width=20, command=self.check_sync_func, fg="#f7931a", bd=2.5, state="disabled", text="Check Node Sync Status", bg="#4f697f", font=("Arial", 9))
        self.explorer_check_sync_btn.pack(side=tk.LEFT, padx=(225,0), fill=tk.Y)
        
        # Explorer Textbox
        self.explorer_textbox_frame = tk.Frame(self.explorer_outer_frame)
        self.explorer_textbox_frame.pack() 
        self.explorer_textbox = scrolledtext.ScrolledText(self.explorer_textbox_frame, bg="#414850", fg="white", font=("Segoe", 11), wrap=tk.WORD, width=68, height=11)
        self.explorer_textbox.tag_configure("center_tag", justify="center")
        self.explorer_textbox.tag_add("center_tag", "1.0", "1.end")
        self.explorer_textbox.pack(pady=(8), padx=(8), anchor="w")
        self.nov_logo = tk.PhotoImage(file="nov_logo.png")
        self.explorer_textbox.image_create("end", image=self.nov_logo)
        self.explorer_textbox.image = self.nov_logo


        #################
        # Address Widgets
        #################
        # Address Outer Frame
        self.create_address_outer_frame = tk.Frame(root, relief=tk.SUNKEN, borderwidth=2, bg="#414850")
        self.create_address_outer_frame.pack(pady=25)
        self.create_address_outer_frame.pack_forget()

        # Address Label Frame
        self.address_win_label_frame = tk.Frame(self.create_address_outer_frame, bg="#414850")
        self.address_win_label_frame.pack(side="top")

        # Address Label
        self.address_win_label = tk.Label(self.address_win_label_frame, bg="#414850", fg="white", text="Create Bitcoin Address + Public Key + Private Key", font=("Segoe", 11, "bold"))
        self.address_win_label.pack(side='left', pady=25)

        # Address Notice Frame
        self.address_win_notice_frame = tk.Frame(self.create_address_outer_frame, bg="#414850")
        self.address_win_notice_frame.pack(side="top", pady=3)

        # Address Notice
        self.address_win_notice = tk.Label(self.address_win_notice_frame, bg="#414850", fg="white", text="Alert! Add security controls here. This works offline.\n\nTo create Bitcoin Address + Public Key + Private Key:\n1. Click Generate.\n2. Scroll down to view keys.\n3. Copy data by highlighting text and pressing Ctrl+C. Save it to a secure digital location.\n Data will self-destruct after 3 seconds. If you run out of time, click Generate button again.", font=("Segoe", 9))
        self.address_win_notice.pack(side="left")

        # Address Label + Button Frame
        self.create_address_label_button_frame = tk.Frame(self.create_address_outer_frame, bg="#414850")
        self.create_address_label_button_frame.pack()

        # Address Text Frame
        self.create_address_text_frame = tk.Frame(self.create_address_outer_frame, bg="#414850")
        self.create_address_text_frame.pack()

        # Address Copy Clear Frame
        self.create_address_clear_frame = tk.Frame(self.create_address_outer_frame, bg="#414850")
        self.create_address_clear_frame.pack()

        # Address Button
        self.create_address_key_button = tk.Button(self.create_address_label_button_frame, text="G e n e r a t e", command=lambda: [self.create_address_show_delete_keyadd(), self.address_clear_button_enable()], borderwidth=3, fg="white", bg="#4f697f", height=1, width=10, font=("Segoe", 10),)
        self.create_address_key_button.bind("<Enter>", lambda event, h=self.create_address_key_button: h.configure())
        self.create_address_key_button.bind("<Leave>", lambda event, h=self.create_address_key_button: h.configure())
        self.create_address_key_button.pack(pady=10)
        
        # Address Text
        self.create_address_key_text = tk.Text(self.create_address_text_frame, bg="#e2dada", height=4, width=50, fg="black", font=("Segoe", 8))
        self.create_address_key_text = scrolledtext.ScrolledText(self.create_address_text_frame, wrap=tk.WORD, height=4, width=70)
        self.create_address_key_text.bind("<Button-1>", self.create_address_disable_click_master)
        self.create_address_key_text.bind("<Up>", self.adress_move_up)
        self.create_address_key_text.bind("<Down>", self.adress_move_down)
        self.create_address_key_text.pack(pady=(0, 10))
        
        # Address Clear Button
        self.create_address_clear_button = tk.Button(self.create_address_clear_frame, state="disabled", text= "C l e a r",  command= lambda: [self.clear_address_text(), self.address_clear_button_disable()], borderwidth=3, fg="white", bg="#4f697f", height=1, width=7, font=("Segoe", 10))                           
        self.create_address_clear_button.bind("<Enter>'", lambda event, h=self.create_address_clear_button: h.configure())
        self.create_address_clear_button.bind("<Leave>", lambda event, h=self.create_address_clear_button: h.configure())
        self.create_address_clear_button.grid(row=0, column=1,padx=20, pady=(0, 20))


        ##############
        # Send Widgets
        ##############
        # Send Outer Frame
        self.send_outer_frame = tk.Frame(root, relief=tk.SUNKEN, borderwidth=0, bg="#414850")
        self.send_outer_frame.pack()
        self.send_outer_frame.pack_forget()

        # Send Label Frame 
        self.send_frame = tk.Frame(self.send_outer_frame, bg="#414850")
        self.send_frame.pack(side="top", pady=5)
       
        # Send Label
        self.send_label = tk.Label(self.send_frame, bg="#414850", fg="white", text="Send Bitcoin/Send Message", font=("Segoe", 12, "bold"))
        self.send_label.pack(side="left") 
        
        # Send Login
        self.send_log_frame = tk.Frame(self.send_outer_frame, bg="#414850")
        self.send_log_frame.pack(pady=1, padx=3, fill=tk.X)
        
        # Send General
        self.send_label = tk.Label(self.send_outer_frame, text="Enter Details:", anchor="w", bg="#414850", fg="white", font=("Arial", 9))
        self.send_label.pack(fill="x", padx=6, pady=2)
        self.send_process_frame = tk.Frame(self.send_outer_frame, bg="#414850")
        self.send_process_frame.pack(padx=3, fill=tk.X)
        self.sender_address_ent = tk.Entry(self.send_process_frame, bd=2.5, state="normal", justify="center", font=("Arial", 9), width=6)
        self.sender_address_ent.insert(0, self.sender_address_text)
        self.sender_address_ent.pack(side=tk.LEFT, padx=(6,0), pady=(0, 1), fill=tk.BOTH)
        self.sender_address_ent.bind("<FocusIn>", self.sender_focus_in)
        self.sender_address_ent.bind("<FocusOut>", self.sender_focus_out)        
        self.recipient_address_ent = tk.Entry(self.send_process_frame, bd=2.5, state="normal", justify="center", font=("Arial", 9), width=8)
        self.recipient_address_ent.insert(0, self.recipient_address_text)        
        self.recipient_address_ent.pack(side=tk.LEFT, pady=(0, 1), fill=tk.BOTH)
        self.recipient_address_ent.bind("<FocusIn>", self.recipient_focus_in)
        self.recipient_address_ent.bind("<FocusOut>", self.recipient_focus_out)        
        self.send_amount_ent = tk.Entry(self.send_process_frame, bd=2.5, state="normal", justify="center", font=("Arial", 9), width=7)
        self.send_amount_ent.insert(0, self.recipient_amount_text)        
        self.send_amount_ent.pack(side=tk.LEFT, pady=(0, 1), fill=tk.BOTH)
        self.send_amount_ent.bind("<FocusIn>", self.amount_focus_in)
        self.send_amount_ent.bind("<FocusOut>", self.amount_focus_out)
        self.send_message_ent = tk.Entry(self.send_process_frame, bd=2.5, state="normal", justify="center", font=("Arial", 9), width=13)
        self.send_message_ent.insert(0, self.sender_message_text)        
        self.send_message_ent.pack(side=tk.LEFT, pady=(0, 1), fill=tk.BOTH)
        self.send_message_ent.bind("<FocusIn>", self.message_focus_in)
        self.send_message_ent.bind("<FocusOut>", self.message_focus_out) 
        self.miner_fee_map = {"Low: 2000 Sats": 0.00002000, " Medium: 4000 Sats": 0.00004000, "High: 200000 Sats":  0.00200000}
        self.miner_fee_var = tk.StringVar(value="  Miner's Fee")
        self.miner_fee_menu = tk.OptionMenu(self.send_process_frame, self.miner_fee_var, *self.miner_fee_map.keys())
        self.miner_fee_menu.config(font=("Arial", 9), bd=2.5, bg="white",relief=tk.RIDGE, width=14)
        self.miner_fee_menu.pack(side=tk.LEFT)
        self.send_btn = tk.Button(self.send_process_frame, command=self.send_pre_validate_clicked, bd=2.5, state="normal", text="Pre-Check", bg="#4f697f", fg="#f7931a", font=("Arial", 9, "bold"), width=6)
        self.send_btn.pack(side=tk.LEFT, padx=(0, 1), fill=tk.Y)
        self.send_endsteps_btn = tk.Button(self.send_process_frame, command=self.send_dialog, bd=2.5, state="disabled", text="Final Check", bg="#4f697f", fg="#f7931a", font=("Ariel", 9, "bold"), width=8)
        self.send_endsteps_btn.pack(side=tk.LEFT, padx=(0, 6), fill=tk.Y) 
                
        # Send Textbox
        self.send_results_label = tk.Label(self.send_outer_frame, text="Results / Notifications", anchor="w", bg="#414850", fg="white", font=("Arial", 9))
        self.send_results_label.pack(fill="x", padx=6, pady=8)
        self.send_textbox_frame = tk.Frame(self.send_outer_frame)
        self.send_textbox_frame.pack()         
        self.send_textbox = scrolledtext.ScrolledText(self.send_textbox_frame, bg="#414850", fg="white", font=("Segoe", 11), wrap=tk.WORD, width=68, height=11)
        self.send_textbox.tag_configure("center_tag", justify="center")
        self.send_textbox.tag_add("center_tag", "1.0", "1.end")
        self.send_textbox.insert("end", self.send_textbox_text)
        self.send_textbox.pack(pady=(13), padx=(8), anchor="w")
        self.nov_logo = tk.PhotoImage(file="nov_logo.png")
        self.send_textbox.image_create("1.0", image=self.nov_logo)
        self.send_textbox.image = self.nov_logo  
        
        
    ################
    # Home Functions
    ################
    def main_home_click(self):
        self.home_outer_frame.pack_forget()
        self.explorer_outer_frame.pack_forget()
        self.create_address_outer_frame.pack_forget()
        self.send_outer_frame.pack_forget()
        self.main_explorer_button.config(state="normal")
        self.main_gen_address_button.config(state="normal")
        self.main_send_button.config(state="normal")
        self.main_home_button.config(state="disabled")
        self.home_outer_frame.pack()
        self.create_address_key_text.delete("1.0", "end")


    def main_explorer_click(self):
        self.home_outer_frame.pack_forget()
        self.main_explorer_button.config(state="disabled")
        self.main_gen_address_button.config(state="disabled") 
        self.main_send_button.config(state="disabled")       
        self.explorer_outer_frame.pack()
        self.main_home_button.config(state="normal")
        self.main_home_button.config(fg="#f7931a")


    def main_gen_address_click(self):
        self.home_outer_frame.pack_forget()
        self.main_explorer_button.config(state="disabled")
        self.main_gen_address_button.config(state="disabled")        
        self.main_send_button.config(state="disabled")
        self.create_address_outer_frame.pack()
        self.main_home_button.config(state="normal")
        self.main_home_button.config(fg="#f7931a")


    def main_send_click(self):
        self.home_outer_frame.pack_forget()
        self.main_explorer_button.config(state="disabled")
        self.main_gen_address_button.config(state="disabled")
        self.main_send_button.config(state="disabled")        
        self.send_outer_frame.pack()
        self.main_home_button.config(state="normal")
        self.main_home_button.config(fg="#f7931a")        
    

    ####################
    # Explorer Functions
    ####################
    def display_result(self, text):
        self.explorer_textbox.config(state="normal")
        self.explorer_textbox.delete(1.0, tk.END)
        self.nov_logo = tk.PhotoImage(file="nov_logo.png")
        self.explorer_textbox.image_create('end', image=self.nov_logo)
        self.explorer_textbox.image = self.nov_logo
        self.explorer_textbox.insert(tk.END, text)
        self.explorer_textbox.see("1.0")  

    def clear_result(self):
        self.explorer_textbox.delete(1.0, tk.END)
        self.explorer_textbox.config(state="normal")        
    
    def user_focus_in(self, event):
            if self.explorer_log_user.get() == "Enter Node Username":
                self.explorer_log_user.delete(0, "end")  
                self.explorer_log_user.insert(0, "")
                self.explorer_log_user.config(show="*")
    
    def user_focus_out(self, event):
            if self.explorer_log_user.get() == "":
                self.explorer_log_user.insert(0, "Enter Node Username")
                self.explorer_log_user.config(show='')
    
    def pass_focus_in(self, event):
        if self.explorer_log_pass.get() == "Enter Node Password":
            self.explorer_log_pass.delete(0, "end")  
            self.explorer_log_pass.insert(0, "")
            self.explorer_log_pass.config(show="*")

    def pass_focus_out(self, event):
        if self.explorer_log_pass.get() == "":
            self.explorer_log_pass.insert(0, "Enter Node Password")
            self.explorer_log_pass.config(show='')
   
    def bal_tx_focus_in(self, event):
        entry = event.widget 
        if entry.get() == self.check_default_text:
            entry.delete(0, tk.END)

    def bal_tx_focus_out(self, event):
        entry = event.widget  
        if not entry.get():
            entry.insert(0, self.check_default_text)

    
    # Connect
    def connect_click(self):
        username = self.explorer_log_user.get().strip()
        password = self.explorer_log_pass.get().strip()
        credentials = f'{username}:{password}'
        encoded = base64.b64encode(credentials.encode("utf-8")).decode("utf-8")
        auth_header = f"Basic {encoded}"        
        self.rpc_username = username
        self.rpc_auth_header = auth_header
        del password
        self.root.update_idletasks()

        result_blockchain_info = rpc_calls.node_connection(
            self.rpc_host,
            self.rpc_port,
            self.rpc_auth_header
        )

        if result_blockchain_info["success"]:
            self.display_result(result_blockchain_info["data"])
            self.explorer_log_user.delete(0, tk.END)
            self.explorer_log_pass.delete(0, tk.END)
            self.explorer_log_user.config(state="disabled")
            self.explorer_log_pass.config(state="disabled")
            self.explorer_log_connect_btn.config(state="disabled", text="Connected to Local Bitcoin Node")
            self.explorer_check_address_ent.config(state="normal")
            self.explorer_check_balance_tx_btn.config(state="normal")
            self.explorer_check_messages_btn.config(state="normal")
            self.explorer_check_sync_btn.config(state="normal")
            
        else:
            self.explorer_textbox.delete(1.0, tk.END)            
            self.explorer_textbox.config(state="normal")
            self.explorer_log_user.delete(0, tk.END)
            self.explorer_log_pass.delete(0, tk.END)
            self.explorer_textbox.insert(tk.END, "Node Login Error: Enter correct Bitcoin Node username and password.") 
            self.explorer_log_user.config(state="normal")
            self.explorer_log_pass.config(state="normal")
            self.explorer_log_connect_btn.config(state="normal", text="Connect to Local Bitcoin Node", fg="#f7931a")            
            self.root.after(15000, self.clear_result)   
    

    def connect_status(self):
        try:
            rpc_calls.node_connection(
                self.rpc_host,
                self.rpc_port,
                self.rpc_auth_header
            )
            return True
        except Exception as e:
            self.display_result(f"Node Connection Error: {e}")
            return False

    
    # Sync
    def check_sync_func(self):
        try:
            self.general_sync_helper()
            self.explorer_check_address_ent.delete(0, tk.END)
            self.explorer_check_address_ent.insert(0, self.check_default_text)
            self.explorer_check_address_ent.master.focus_set()

        except Exception as e:
            error_msg = f"Error: Can't determine sync status.: {e}"
            self.handle_sync_error(error_msg)
            self.explorer_check_address_ent.delete(0, tk.END)
            self.explorer_check_address_ent.insert(0, self.check_default_text)
            self.explorer_check_address_ent.master.focus_set()      

        
    def general_sync_helper(self):
        result_blockchain_info = rpc_calls.node_sync(
            self.rpc_host,
            self.rpc_port,
            self.rpc_auth_header
        )

        if not result_blockchain_info.get("success"):
            self.display_result("Check Bitcoin Node connection.")
            self.not_sync_helper()
            return

        sync_details = result_blockchain_info["sync_details"]
        is_synced = result_blockchain_info["is_synced"]
        initial_download = sync_details.get("initialblockdownload", False)

        if is_synced:
            self.display_result("Node is fully synchronized.")
            self.sync_helper()            

            self.explorer_check_address_ent.delete(0, "end")
            self.explorer_check_address_ent.insert(0, self.check_default_text)
            self.explorer_check_balance_tx_btn.config(state="normal")
            return

        if initial_download:
            self.display_result("Try again later. The node is not fully synchronized.\n\n")
            self.sync_helper()

    
    def not_sync_helper(self):
        self.explorer_textbox.delete(1.0, tk.END)            
        self.explorer_textbox.config(state="normal")
        self.explorer_log_user.delete(0, tk.END)
        self.explorer_log_pass.delete(0, tk.END)
        self.explorer_log_user.config(state="normal")
        self.explorer_log_pass.config(state="normal")
        self.explorer_log_connect_btn.config(state="normal", text="Connect to Local Bitcoin Node", fg="#f7931a")            
    
    def sync_helper(self):
        self.explorer_log_user.delete(0, tk.END)
        self.explorer_log_pass.delete(0, tk.END)
        self.explorer_log_user.config(state="disabled")
        self.explorer_log_pass.config(state="disabled")
        self.explorer_log_connect_btn.config(state="disabled", text="Connected to Local Bitcoin Node")

    def handle_sync_error(self, error_msg: str):
        self.display_result(error_msg)
        self.not_sync_helper()

    def sync_status(self):
        try:
            result_blockchain_info = rpc_calls.node_sync(
                self.rpc_host,
                self.rpc_port,
                self.rpc_auth_header
            )
            is_synced = result_blockchain_info.get("is_synced", False)
            initial_download = result_blockchain_info.get("sync_details", {}).get("initialblockdownload", False)
            
            if is_synced and not initial_download:
                return True
            else:
                if initial_download:
                    msg = ("Try again later. The node is not fully synchronized.\n\n")
                else:
                    msg = "Node synchronization status could not be determined."
                self.display_result(msg)
                return False
            
        except Exception as e:
            self.display_result(f"Synchronization check error: {e}")
            return False
    
        
    # Check Balance & TX
    def check_bal_tx_thread(self, address: str) -> None:
        def _fmt_btc(v):
            if v is None or v == "N/A" or v == "":
                return "N/A"
            return f"{Decimal(str(v)):.8f}"

        try:
            result = rpc_calls.fetch_latest_balance_transactions(
                self.rpc_host, self.rpc_port, self.rpc_auth_header, address, limit=30
            )

            if not result.get("success"):
                self.display_result("\nFailed to scan address. Please try again.")
                return

            data = result.get("data", {})
            if not isinstance(data, dict):
                self.display_result("Invalid response format.")
                return

            total_balance_fmt = _fmt_btc(data.get("total_balance", "N/A"))

            if total_balance_fmt == "0.00000000":
                balance_line = f"OP_RETURN Message: {total_balance_fmt}\n"
            else:
                balance_line = f"Total Balance: {total_balance_fmt} tBTC\n"

            full_output = (
                f'Address: {data.get("address", "N/A")}\n'
                f'{balance_line}'
                f'Note: Display is limited to the 30 most recent transactions.\n'
                f'Confirmed Transactions Found: {data.get("confirmed_transactions_found", "N/A")}\n'
            )

            transactions = data.get("transactions", [])
            if transactions:
                full_output += "\n"
                for i, tx in enumerate(reversed(transactions), start=1):
                    tx_info = (
                        f"--- Transaction #{i} ---\n"
                        f"TXID: {tx.get('txid', '')}\n"
                        f"Confirmations: {tx.get('confirmations', 'N/A')}\n"
                        f"Time: {tx.get('time', 'N/A')}\n"
                        f"Sender: {tx.get('sender') or 'N/A'}\n"
                        f'Recipients ({len(tx.get("recipients", []))}):\n'
                    )

                    for j, recipient in enumerate(tx.get("recipients", []), start=1):
                        rec_address = recipient.get('address', '')  
                        value = _fmt_btc(recipient.get('value', 'N/A'))
                        tx_info += f"  [{j}] {rec_address}: {value} tBTC\n"

                    full_output += tx_info + "\n"
            else:
                full_output += "No confirmed transactions.\n\n"

            self.display_result(full_output)

        except Exception as e:
            self.display_result(f"Error: {e}")

        finally:
            self.explorer_check_balance_tx_btn.config(state="normal")
            self.explorer_check_messages_btn.config(state="normal")
        

    def check_balance_clicked(self) -> None:
        self.explorer_textbox.delete(1.0, tk.END)
        address = self.explorer_check_address_ent.get().strip()

        if not address:
            self.display_result("Please enter an address to check.")
            return

        self.explorer_check_balance_tx_btn.config(state="disabled")
        self.explorer_check_messages_btn.config(state="disabled")

        threading.Thread(
            target=self.validate_and_check_balance_tx,
            args=(address,),
            daemon=True
            ).start()    

    
    def validate_and_check_balance_tx(self, address: str) -> None:
        try:
            val_result = rpc_calls.validate_address(
                self.rpc_host,
                self.rpc_port,
                self.rpc_auth_header,
                address
            )

            if not val_result["success"]:
                self.root.after(0, self.display_result, f"\nAddress validation failed: {val_result['data']} Enter a valid address.")
                self.root.after(0, lambda: self.explorer_check_balance_tx_btn.config(state="normal"))
                self.root.after(0, lambda: self.explorer_check_messages_btn.config(state="normal"))
                self.root.after(0, lambda: self.explorer_check_address_ent.config(bg="white"))
                return

            result_blockchain_info = rpc_calls.node_sync(
                self.rpc_host,
                self.rpc_port,
                self.rpc_auth_header
            )
            
            is_synced = result_blockchain_info.get("is_synced", False)
            initial_download = result_blockchain_info.get("sync_details", {}).get("initialblockdownload", False)

            if is_synced and not initial_download:
                self.display_result("Processing Address Balance and Transaction Details ...")
                thread = threading.Thread(target=self.check_bal_tx_thread, args=(address,), daemon=True)
                thread.start()
                self.explorer_check_address_ent.insert(0, self.check_default_text)                
            else:
                if initial_download:
                    msg = ("Try again later. The node is not fully synchronized.\n\n")
                    
                else:
                    msg = "Error: Node synchronization status could not be determined."
                    
                self.root.after(0, self.display_result, msg)
                self.root.after(0, lambda: self.explorer_check_balance_tx_btn.config(state="normal"))
                self.root.after(0, lambda: self.explorer_check_messages_btn.config(state="normal"))
                self.root.after(0, lambda: self.explorer_check_address_ent.config(bg="white"))                
            
            self.explorer_check_address_ent.delete(0, tk.END)
            self.explorer_check_address_ent.insert(0, self.check_default_text)
            self.explorer_check_address_ent.master.focus_set()

        except Exception as e:
            gen_error_msg = f"Error during address validation before checking balance and tx: {e}"
            self.root.after(0, self.display_result, gen_error_msg)
            self.root.after(0, lambda: self.explorer_check_balance_tx_btn.config(state="normal"))
            self.root.after(0, lambda: self.explorer_check_messages_btn.config(state="normal"))
            self.root.after(0, lambda: self.explorer_check_address_ent.config(bg="white"))            
            self.handle_sync_error(gen_error_msg)


    ###########
    # Messenger
    ###########
    def messenger_thread(self, address: str) -> None:
        try:
            result = rpc_calls.fetch_latest_opreturn_messages(
                self.rpc_host, self.rpc_port, self.rpc_auth_header, address, limit=30, 
            )

            if not isinstance(result, dict):
                self.root.after(0, self.display_result, f"Bad response type: {type(result).__name__}")
                return

            if not result.get("success"):
                error_detail = result.get("data", "Unknown error")
                self.root.after(0, self.display_result, f"Failed to scan address. Detail: {error_detail}")
                return

            data = result.get("data", {})
            if not isinstance(data, dict):
                self.root.after(0, self.display_result, "Invalid response format: 'data' is not a dictionary.")
                return

            full_output = (
                f'Address: {data.get("address", "N/A")}\n'
                f'Messages Displayed: {len(data.get("messages", []))}\n'
                f'Note: Display is limited to the 30 most recent messages in the last 48 hours.\n\n'                
            )

            messages = data.get("messages", [])

            if isinstance(messages, list):
                if messages:
                    for i, msg in enumerate(messages, start=1):
                        if not isinstance(msg, dict):
                            full_output += f'--- Skipped invalid entry #{i} (type: {type(msg).__name__}) ---\n\n'
                            continue

                        full_output += (
                            f'--- Message #{i} ---\n'
                            f'TXID: {msg.get("txid", "N/A")}\n'
                            f'Timestamp: {msg.get("timestamp", "N/A")}\n'
                            f'Sender: {msg.get("sender", "—")}\n'
                            f'Message: {str(msg.get("message", ""))[:100]}\n\n'
                        )
                else:
                    full_output += 'No messages found.\n\n'
            else:
                full_output += "Invalid format: 'messages' not a list.\n\n"

            self.root.after(0, self.display_result, full_output)

        except Exception as e:
            self.root.after(0, self.display_result, f"Error: {e}")

        finally:
            self.root.after(0, lambda: self.explorer_check_balance_tx_btn.config(state="normal"))
            self.root.after(0, lambda: self.explorer_check_messages_btn.config(state="normal"))


    def messenger_clicked(self) -> None:
            self.explorer_textbox.delete(1.0, tk.END)
            address = self.explorer_check_address_ent.get().strip()
            
            if not address:
                self.display_result("Please enter an address to check.")
                return

            self.explorer_check_messages_btn.config(state="disabled")
            self.explorer_check_balance_tx_btn.config(state="disabled")

            threading.Thread(
                target=self.validate_and_check_messages,
                args=(address,),
                daemon=True
            ).start()


    def validate_and_check_messages(self, address: str) -> None:
        try:
            val_result = rpc_calls.validate_address(
                self.rpc_host,
                self.rpc_port,
                self.rpc_auth_header,
                address
            )

            if not val_result["success"]:
                self.root.after(0, self.display_result, f"\nAddress validation failed: {val_result["data"]}")
                self.root.after(0, lambda: self.explorer_check_balance_tx_btn.config(state="normal"))
                self.root.after(0, lambda: self.explorer_check_messages_btn.config(state="normal"))
                self.root.after(0, lambda: self.explorer_check_address_ent.config(bg="white"))
                return

            result_blockchain_info = rpc_calls.node_sync(
                self.rpc_host,
                self.rpc_port,
                self.rpc_auth_header
            )

            is_synced = result_blockchain_info.get("is_synced", False)
            initial_download = result_blockchain_info.get("sync_details", {}).get("initialblockdownload", False)

            if is_synced and not initial_download:
                self.display_result("Processing Address Messages ...")
                thread = threading.Thread(target=self.messenger_thread, args=(address,), daemon=True)
                thread.start()
                self.explorer_check_address_ent.insert(0, self.check_default_text)
            else:
                if initial_download:
                    msg = ("Try again later. The node is not fully synchronized.\n\n")
                else:
                    msg = "Node synchronization status could not be determined."

                self.root.after(0, self.display_result, msg)
                self.root.after(0, lambda: self.explorer_check_balance_tx_btn.config(state="normal"))
                self.root.after(0, lambda: self.explorer_check_messages_btn.config(state="normal"))
                self.root.after(0, lambda: self.explorer_check_address_ent.config(bg="white"))

            self.explorer_check_address_ent.delete(0, tk.END)
            self.explorer_check_address_ent.insert(0, self.check_default_text)
            self.explorer_check_address_ent.master.focus_set()

        except Exception as e:
            gen_error_msg = f"Error during address validation before messages: {e}"
            self.root.after(0, self.display_result, gen_error_msg)
            self.root.after(0, lambda: self.explorer_check_balance_tx_btn.config(state="normal"))
            self.root.after(0, lambda: self.explorer_check_messages_btn.config(state="normal"))
            self.root.after(0, lambda: self.explorer_check_address_ent.config(bg="white"))            
            self.handle_sync_error(gen_error_msg)       

    
    ###################
    # Address Functions
    ###################  
    def create_address_disable_click_master(self, event):
        if not self.create_address_key_text.get("1.0", "end-1c"): 
            return "break"   


    def create_address_key_address(self): 
        self.clear_address_text()
        try:
            addr, tweaked_privkey, tweaked_pubkey = master_key.iden()            
            self.content_key_address = f"\nBitcoin Address: {addr} \n\n\nPrivate Key: {tweaked_privkey}\n\n\nPublic Key: {tweaked_pubkey}" 
            return self.content_key_address
        
        except Exception as e:
            error_message = f"Error occurred: {str(e)}"
            self.create_address_key_text.delete("1.0","end")
            self.create_address_key_text.insert(tk.END, error_message)

    def create_address_show_delete_keyadd(self):
        self.key_add = self.create_address_key_address()
        self.disable_button = self.create_address_key_dis_but(self.create_address_key_button, 3)
        self.create_address_key_text.tag_configure("center", justify="center") 
        self.create_address_key_text.insert(tk.INSERT, self.key_add)
        self.create_address_key_text.tag_add("center", "1.0", "end")
        self.create_address_key_text.after(3000, self.create_address_delete_keyadd)    
        self.create_address_key_button.update()    
        

    def create_address_key_dis_but(self, button, delay):
        self.create_address_key_button.config(state="disabled")
        self.root.after(delay*1500, self.create_address_key_enab_but)

    def create_address_key_enab_but(self):
        self.create_address_key_button.config(state="normal")

    def create_address_delete_keyadd(self):
        self.create_address_key_text.delete("1.0","end")        

    def adress_move_up(self, event):
        self.create_address_key_text.mark_set("insert", "insert-1lines") 
        self.create_address_key_text.see("insert") 
        return 'break'


    def adress_move_down(self, event):
        self.create_address_key_text.mark_set("insert", "insert+1lines") 
        self.create_address_key_text.see("insert") 
        return "break"      

    def address_clear_button_enable(self):
        self.create_address_clear_button.config(state="normal")

    def address_clear_button_disable(self):
        self.create_address_clear_button.config(state="disabled")

    def clear_address_text(self):
        self.create_address_key_text.delete("1.0", "end")  
   

    #####################    
    # Send Pre-Validation
    #####################
    def reset_for_send_success(self):
        self.sender_address_ent.config(state="normal")
        self.recipient_address_ent.config(state="normal")
        self.send_amount_ent.config(state="normal")
        self.send_message_ent.config(state="normal")                       
        self.sender_address_ent.delete(0, tk.END)
        self.recipient_address_ent.delete(0, tk.END)
        self.send_amount_ent.delete(0, tk.END)
        self.send_message_ent.delete(0, tk.END)                
        self.sender_address_ent.insert(0, self.sender_address_text)
        self.recipient_address_ent.insert(0, self.recipient_address_text)
        self.send_amount_ent.insert(0, self.recipient_amount_text)
        self.send_message_ent.insert(0, self.sender_message_text)

    def clear_and_reset_boxes(self):
        self.reset_for_send_success()
        self.display_send_result("")
        
    def display_send_result(self, text):
            self.send_textbox.config(state="normal")
            self.send_textbox.delete(1.0, tk.END)        
            self.nov_logo = tk.PhotoImage(file="nov_logo.png")
            self.send_textbox.image_create("end", image=self.nov_logo)
            self.send_textbox.image = self.nov_logo
            self.send_textbox.insert(tk.END, text)
            self.send_textbox.see("1.0")  
    
    def sender_focus_in(self, event):
            if self.sender_address_ent.get() == self.sender_address_text:
                self.sender_address_ent.delete(0, "end") 
                self.sender_address_ent.insert(0, "")     
    
    def sender_focus_out(self, event):
            if self.sender_address_ent.get() == "":
                self.sender_address_ent.delete(0, "end") 
                self.sender_address_ent.insert(0, self.sender_address_text)

    def recipient_focus_in(self, event):
            if self.recipient_address_ent.get() == self.recipient_address_text:
                self.recipient_address_ent.delete(0, "end") 
                self.recipient_address_ent.insert(0, "")
            
    def recipient_focus_out(self, event):
            if self.recipient_address_ent.get() == self.recipient_address_text:
                self.recipient_address_ent.delete(0, "end") 
                self.recipient_address_ent.insert(0, "")        
        
    def amount_focus_in(self, event):
            if self.send_amount_ent.get() == self.recipient_amount_text:
                self.send_amount_ent.delete(0, "end") 
                self.send_amount_ent.insert(0, "")

    def amount_focus_out(self, event):
            if self.send_amount_ent.get() == "":
                self.send_amount_ent.delete(0, "end") 
                self.send_amount_ent.insert(0, self.recipient_amount_text)

    def message_focus_in(self, event):
            if self.send_message_ent.get() == self.sender_message_text:
                self.send_message_ent.delete(0, "end") 
                self.send_message_ent.insert(0, "")
    
    def message_focus_out(self, event):
            if self.send_message_ent.get() == "":
                self.send_message_ent.delete(0, "end") 
                self.send_message_ent.insert(0, self.sender_message_text)
        
    def get_miner_fee(self):
        return self.miner_fee_map[self.miner_fee_var.get()]
    
    
    def send_prevalidate_thread(self):
        DUST_LIMIT_BTC = Decimal("0.00000546")
        MIN_RELAY_FEE_BTC = Decimal("0.000010")

        sender_address_result = ""
        recipient_address_result = ""
        amount_result = ""
        message_result = ""
        has_error = False
        balance_result = ""
        fee_result = ""
        op_return_message = None

        # Sender
        sender_addr = self.sender_address_ent.get().strip()
        sender_val_result = rpc_calls.validate_address(
            self.rpc_host, self.rpc_port, self.rpc_auth_header, sender_addr
        )
        if sender_val_result["success"]:
            sender_address_result = "Sender address validated successfully.\n\n"
        else:
            sender_address_result = "Sender address validation error: Enter a correct sender address.\n\n"
            has_error = True

        # Recipient
        recipient_addr = self.recipient_address_ent.get().strip()
        recipient_val_result = rpc_calls.validate_address(
            self.rpc_host, self.rpc_port, self.rpc_auth_header, recipient_addr
        )
        if recipient_val_result["success"]:
            recipient_address_result = "Recipient address validated successfully.\n\n"
        else:
            recipient_address_result = "Recipient address validation error: Enter a correct recipient address.\n\n"
            has_error = True

        # Amount
        send_amount = self.send_amount_ent.get().strip()
        send_amount_dec = Decimal("0")

        if cleaner.is_btc_amount_valid(send_amount):
            try:
                send_amount_dec = Decimal(send_amount)
                if send_amount_dec < DUST_LIMIT_BTC:
                    amount_result = (
                        f"Amount validation error: {send_amount_dec:.8f} tBTC is below "
                        f"Dust Limit of {DUST_LIMIT_BTC:.8f} tBTC for Bitcoin Testnet Taproot output.\n\n"
                    )
                    has_error = True
                else:
                    amount_result = "Amount validated successfully.\n\n"
            except Exception:
                amount_result = "Amount validation error: Enter a valid amount (e.g. 0.12345678).\n\n"
                has_error = True
        else:
            amount_result = (
                "Amount validation error: Enter a correct amount value. "
                "It needs 8 decimal points (e.g., 0.12345678).\n\n"
            )
            has_error = True

        # OP_RETURN Message
        sender_message = self.send_message_ent.get().strip()

        if not sender_message:
            message_result = "No message provided.\n\n"
            op_return_message = None
        else:
            is_valid, detail, script_hex = cleaner.is_op_return_message_valid(
                sender_message, max_bytes=80
            )
            if is_valid:
                message_result = "Message validated successfully.\n\n"
                op_return_message = sender_message
            else:
                message_result = f"Message validation error: {detail}\n\n"
                has_error = True
                op_return_message = None

        # Miner fee
        chosen_miner_fee = self.miner_fee_var.get()
        if chosen_miner_fee == "  Miner's Fee":
            self.display_send_result("Error: Choose a miner fee option from the Miner's Fee menu.\n")
            return
        
        chosen_miner_fee = self.get_miner_fee()
        if not isinstance(chosen_miner_fee, Decimal):
            try:
                chosen_miner_fee = Decimal(str(chosen_miner_fee).strip())
            except Exception:
                chosen_miner_fee = Decimal("0")

        if chosen_miner_fee < MIN_RELAY_FEE_BTC:
            fee_result = (
                f"Fee Error: miner fee of {chosen_miner_fee:.8f} tBTC is too low. \n\n"
            )
            has_error = True

        # Balance
        if not has_error:
            try:
                balance_response = rpc_calls.fetch_latest_balance_transactions(
                    self.rpc_host, self.rpc_port, self.rpc_auth_header, sender_addr
                )

                if balance_response["success"]:
                    balance_raw = balance_response["data"].get("total_balance")
                    if balance_raw is not None:
                        balance_dec = Decimal(str(balance_raw))
                        required = send_amount_dec + chosen_miner_fee

                        if balance_dec >= required:
                            balance_result = (
                                f"Your available balance is {balance_dec:.8f} tBTC.\n\n"
                            )
                        else:
                            balance_result = (
                                f"Insufficient balance: {balance_dec:.8f} tBTC available"
                            )
                            has_error = True
                    else:
                        balance_result = "Balance error: balance is unavailable.\n\n"
                        has_error = True
            except Exception as e:
                balance_result = f"Balance error: exception during balance check: {e}\n\n"
                has_error = True

        # Result
        if has_error:
            final_text = (
                "Please resolve the issue/s below and try again."
                f"\n\n‣ {sender_address_result}‣ {recipient_address_result}‣ {amount_result}"
                f"‣ {message_result}‣ {fee_result}‣ {balance_result}"
            )
            self.clear_and_reset_boxes()
            self.display_send_result(final_text)
        else:
            self._validation_data = {
                "sender_address": sender_addr,
                "recipient_address": recipient_addr,
                "amount": send_amount,          
                "message": op_return_message,
                "miner_fee": chosen_miner_fee,
            }

            self.display_send_result(
                "Sending pre-validation is successful! To proceed, click the Final Check button."
            )
            self.sender_address_ent.delete(0, tk.END)
            self.recipient_address_ent.delete(0, tk.END)
            self.send_amount_ent.delete(0, tk.END)
            self.send_message_ent.delete(0, tk.END)
            self.explorer_check_messages_btn.config(state="disabled")
            self.sender_address_ent.config(state="disabled")
            self.recipient_address_ent.config(state="disabled")
            self.send_amount_ent.config(state="disabled")
            self.send_message_ent.config(state="disabled")
            self.send_btn.config(state="disabled")
            self.send_endsteps_btn.config(state="normal")
            self.miner_fee_var.set("  Miner's Fee")
            self.miner_fee_menu.config(textvariable=self.miner_fee_var)

    
    def send_pre_validate_clicked(self):
        self._validation_data = None

        result_blockchain_info = rpc_calls.node_sync(
            self.rpc_host, self.rpc_port, self.rpc_auth_header
        )
        is_synced = result_blockchain_info.get("is_synced", False)
        initial_download = result_blockchain_info.get("sync_details", {}).get(
            "initialblockdownload", False
        )

        if is_synced and not initial_download:
            self.display_send_result("Processing Sending Pre-Validation ...")
            thread = threading.Thread(target=self.send_prevalidate_thread, daemon=True)
            thread.start()
        else:
            if initial_download:
                self.display_send_result("Try again later. The node is not fully synchronized.\n\n")
            else:
                self.display_send_result("Node synchronization status could not be determined.")

    
    def send_dialog(self):
        check_dialog = tk.Toplevel(self.root)
        check_dialog.title("Alert! Add Security Controls Here")
        check_dialog.grab_set()

        check_content = tk.Frame(check_dialog, padx=20, pady=20, bg="#4f697f")
        check_content.pack(fill=tk.BOTH, expand=True)

        check_proceed_frame = tk.Frame(check_content)
        check_proceed_frame.pack(pady=(0, 5))

        check_label = tk.Label(check_proceed_frame, text="Unlock:")
        check_label.pack(side="left", padx=(0, 5))

        self.send_final_entry = tk.Entry(check_proceed_frame, show="*", width=30)
        self.send_final_entry.pack(side="left", fill=tk.X, expand=True)

        check_proceed_btn = tk.Button(
            check_proceed_frame,
            text="Send",
            command=lambda: self.send_btn_dialog_clicked(check_dialog),
            fg="#f7931a",
            bg="#41596c",
            relief=tk.RAISED,
            bd=3,
        )
        check_proceed_btn.pack(side="left", padx=(5, 0))

        check_dialog.update_idletasks()
        w = check_dialog.winfo_reqwidth()
        h = check_dialog.winfo_reqheight()
        sw = check_dialog.winfo_screenwidth()
        sh = check_dialog.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        check_dialog.geometry(f'{w}x{h}+{x}+{y}')
        check_dialog.protocol('WM_DELETE_WINDOW', check_dialog.destroy)

    
    def send_btn_dialog_clicked(self, check_dialog):
        check_proceed = self.send_final_entry.get().strip()
        if not check_proceed:
            self.display_send_result("Error: entry box is empty.")
            check_dialog.destroy()
            return

        result_blockchain_info = rpc_calls.node_sync(
            self.rpc_host, self.rpc_port, self.rpc_auth_header
        )
        is_synced = result_blockchain_info.get("is_synced", False)
        initial_download = result_blockchain_info.get("sync_details", {}).get(
            "initialblockdownload", False
        )

        if is_synced and not initial_download:
            self.display_send_result("Processing Sending Finalization ...")
            thread = threading.Thread(
                target=self.send_final_thread, args=(check_proceed, check_dialog)
            )
            thread.start()
        else:
            if initial_download:
                self.display_send_result(
                    "Try again later. The node is not fully synchronized.\n\n"
                )
            else:
                self.display_send_result("Sync error: make sure you are connected to Bitcoin Testnet4 node. Go to Explorer Window for node login.")

            check_dialog.destroy()
    
    
    def send_final_thread(self, check_proceed, check_dialog):
        try:
            if check_dialog and check_dialog.winfo_exists():
                check_dialog.destroy()
            check_dialog = None

            check_proceed = str(check_proceed).strip() if check_proceed is not None else ""

            if not check_proceed:
                self.display_send_result("Error: You failed to enter your key. Try again and click the 'Final Check' button.")
                self.send_endsteps_btn.config(state="normal")
                return

            if len(check_proceed) != 64 or not all(c in "0123456789abcdefABCDEF" for c in check_proceed):
                self.display_send_result("Error: Please enter a 64-character key and click the 'Final Check' button.")
                self.send_endsteps_btn.config(state="normal")
                return

            key_check = rpc_calls.hex_to_tap(
                check_proceed, network="testnet", compressed=True
            )

            if not isinstance(key_check, dict) or not key_check.get("success"):
                err = key_check.get("error") if isinstance(key_check, dict) else None
                msg = f"Invalid: {err}" if err else "Contact the Developer. Error: Hex string could not be converted to Taproot"
                self.display_send_result(msg)
                self.send_endsteps_btn.config(state="normal")
                return

            if "tap" not in key_check:
                self.display_send_result("Contact the Developer. Error: Response from hex_to_tap does not contain 'tap'.")
                self.send_endsteps_btn.config(state="normal")
                return
            private_key_tap = key_check["tap"]

            d = getattr(self, "_validation_data", None)
            if not isinstance(d, dict):
                self.display_send_result("Error: Run Pre-Check first.")
                self.reset_for_send_success()
                self.send_btn.config(state="normal")
                self.send_endsteps_btn.config(state="disabled")
                return

            required = ("sender_address", "recipient_address", "amount", "miner_fee", "message")
            if not all(k in d for k in required):
                self.display_send_result("Contact the Developer. Error: Validation data is incomplete.")
                self.send_endsteps_btn.config(state="normal")
                return

            try:
                amount_btc = Decimal(str(d["amount"]).strip())
                miner_fee = Decimal(str(d["miner_fee"]).strip())
            except Exception as e:
                self.display_send_result(f"Contact the Developer. Validation error: {e}")
                self.send_endsteps_btn.config(state="normal")
                return

            sender_address = d["sender_address"]
            recipient_address = d["recipient_address"]
            op_message = d["message"]

            res = rpc_calls.sign_and_send_taproot_keypath(
                self.rpc_host, self.rpc_port, self.rpc_auth_header,
                sender_address, recipient_address, amount_btc, miner_fee,
                private_key_tap, op_return_message=op_message
            )

            if not isinstance(res, dict):
                self.display_send_result(f"Contact the Developer. Error: {type(res)}")
                return

            if res.get("success"):
                txid = res.get("data", {}).get("Transaction ID", "—")
                self.display_send_result(f"Sending successful!\nTransaction ID: {txid}")
                self.reset_for_send_success()
                self.send_btn.config(state="normal")
                self.send_endsteps_btn.config(state="disabled")

            else:
                err = res.get("error", "Unknown error")

                if err == "Signing incomplete. Wrong private key. Click the 'Final Check' button to continue.":
                    self.display_send_result(err)
                    self.send_endsteps_btn.config(state="normal")

                elif isinstance(err, str) and err.startswith("Increase miner's fee."):
                    self.display_send_result(err)
                    self.reset_for_send_success()
                    self.send_btn.config(state="normal")
                    self.send_endsteps_btn.config(state="disabled")

                else:
                    self.display_send_result("Sending error. Click the 'Final Check' button and enter the correct private key.\n")
                    self.send_endsteps_btn.config(state="normal")

        except Exception as e:
            self.display_send_result(f"Sending error. Click the 'Final Check' button and enter the correct private key.")
            self.send_endsteps_btn.config(state="normal")


    #######
    # Reset
    #######
    def reset_app(self):
            os.execv(sys.executable, [sys.executable] + sys.argv)

    
    #########
    # The End
    #########
    def on_close(self):
        self.explorer_log_user = None 
        self.explorer_log_pass = None
        self.explorer_check_address_ent = None
        self.rpc_username = None
        self.rpc_auth_header = None
        self.explorer_textbox = None
        self.content_key_address = None
        self.create_address_key_text = None
        self.sender_address_ent = None
        self.recipient_address_ent = None
        self.send_amount_ent = None
        self.send_message_ent = None
        self.send_final_entry = None
        self.send_textbox_text = ""        
        self.root.destroy()
        

#################
# Run Application
#################
main_root = tk.Tk()
home_instance = Home(main_root)
main_root.mainloop()
