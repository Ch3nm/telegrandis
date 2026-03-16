import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import requests
import time
import json

"""
    /;_____/\
   /  .   .  \
  ( ==  ^  == )
   )         (
  (           )
 ( (  )   (  ) )
(__(__)___(__)__)
"""

class main:
    def __init__(self, root):
        self.root = root
        self.root.title("telegrandis - привет")
        self.root.geometry("650x700")
        
        # thread control flags
        self.redirecting = False
        self.listening = False
        self.last_update_id = None
        
        self.createWidgets()

    def createWidgets(self):
      
        # --- global configs ---
        config_frame = ttk.LabelFrame(self.root, text="Global Configs")
        config_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(config_frame, text="Bot Token:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.token_var = tk.StringVar()
        ttk.Entry(config_frame, textvariable=self.token_var, width=40).grid(row=0, column=1, padx=5, pady=5, columnspan=2)

        ttk.Label(config_frame, text="Input Channel ID:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.in_channel_var = tk.StringVar()
        ttk.Entry(config_frame, textvariable=self.in_channel_var, width=20).grid(row=1, column=1, padx=5, pady=5, sticky="w")

        ttk.Label(config_frame, text="Output Channel ID:").grid(row=1, column=2, padx=5, pady=5, sticky="e")
        self.out_channel_var = tk.StringVar()
        ttk.Entry(config_frame, textvariable=self.out_channel_var, width=20).grid(row=1, column=3, padx=5, pady=5, sticky="w")

        ttk.Label(config_frame, text="Webhook Link:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.webhook_var = tk.StringVar()
        ttk.Entry(config_frame, textvariable=self.webhook_var, width=40).grid(row=2, column=1, padx=5, pady=5, columnspan=3, sticky="w")

        ttk.Label(config_frame, text="Rate Limit:").grid(row=3, column=0, padx=5, pady=5, sticky="e")
        self.rate_slider = ttk.Scale(config_frame, from_=0.1, to=1.0, orient="horizontal", value=0.3)
        self.rate_slider.grid(row=3, column=1, padx=5, pady=5, sticky="w")
        
        # rate limit label (slider)
        self.rate_label = ttk.Label(config_frame, text="0.30s")
        self.rate_label.grid(row=3, column=2, sticky="w")
        self.rate_slider.configure(command=lambda val: self.rate_label.config(text=f"{float(val):.2f}s"))

        # tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=5)

        # tab 1
        self.tab_redirect = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_redirect, text="Tab 1: Redirect")
        self.setupRedirectTab()

        # tab 2
        self.tab_info = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_info, text="Tab 2: Get Info")
        self.setupInfoTab()

        # tab 3
        self.tab_send = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_send, text="Tab 3: Send Messages")
        self.setupSendTab()

        # --- output log ---
        log_frame = ttk.LabelFrame(self.root, text="Output Log")
        log_frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.log_area = scrolledtext.ScrolledText(log_frame, height=10, state='disabled')
        self.log_area.pack(fill="both", expand=True, padx=5, pady=5)

    def setupRedirectTab(self):
        ttk.Label(self.tab_redirect, text="Start Message ID:").grid(row=0, column=0, padx=5, pady=10, sticky="e")
        self.start_msg_var = tk.IntVar()
        ttk.Entry(self.tab_redirect, textvariable=self.start_msg_var, width=15).grid(row=0, column=1, padx=5, pady=10)

        ttk.Label(self.tab_redirect, text="End Message ID:").grid(row=0, column=2, padx=5, pady=10, sticky="e")
        self.end_msg_var = tk.IntVar()
        ttk.Entry(self.tab_redirect, textvariable=self.end_msg_var, width=15).grid(row=0, column=3, padx=5, pady=10)

        self.btn_redirect = ttk.Button(self.tab_redirect, text="Start Redirect", command=self.toggleRedirect)
        self.btn_redirect.grid(row=1, column=0, columnspan=4, pady=10)

    def setupInfoTab(self):
        ttk.Button(self.tab_info, text="Get Bot Info (getMe)", command=self.getBotInfo).pack(fill="x", padx=20, pady=10)
        ttk.Button(self.tab_info, text="Check Updates / Webhook Info", command=self.checkUpdates).pack(fill="x", padx=20, pady=10)
        ttk.Button(self.tab_info, text="Set / Remove Webhook", command=self.manageWebhook).pack(fill="x", padx=20, pady=10)

    def setupSendTab(self):
        ttk.Label(self.tab_send, text="Target Channel:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.target_chat_var = tk.StringVar()
        ttk.Entry(self.tab_send, textvariable=self.target_chat_var, width=20).grid(row=0, column=1, padx=5, pady=5, sticky="w")

        ttk.Label(self.tab_send, text="Message:").grid(row=1, column=0, padx=5, pady=5, sticky="ne")
        self.send_msg_text = tk.Text(self.tab_send, height=4, width=40)
        self.send_msg_text.grid(row=1, column=1, padx=5, pady=5, sticky="w", columnspan=2)

        ttk.Button(self.tab_send, text="Send Msg", command=self.sendMessage).grid(row=2, column=1, pady=5, sticky="w")
        
        self.btn_listen = ttk.Button(self.tab_send, text="Start Listening", command=self.toggleListen)
        self.btn_listen.grid(row=2, column=1, pady=5, sticky="e")

    def callApi(self, method, payload=None):
        token = self.token_var.get().strip()
        if not token:
            self.log("error: please enter a bot token.")
            return None
        
        url = f"https://api.telegram.org/bot{token}/{method}"
        try:
            response = requests.post(url, json=payload, timeout=15)
            return response.json()
        except Exception as e:
            self.log(f"network error ({method}): {str(e).lower()}")
            return None

    def log(self, message):
        def updateLog():
            self.log_area.config(state='normal')
            self.log_area.insert(tk.END, f"{message.lower()}\n")
            self.log_area.see(tk.END)
            self.log_area.config(state='disabled')
        self.root.after(0, updateLog)

    def toggleRedirect(self):
        if not self.redirecting:
            self.redirecting = True
            self.btn_redirect.config(text="Stop Redirect")
            threading.Thread(target=self.redirectWorker, daemon=True).start()
        else:
            self.redirecting = False
            self.btn_redirect.config(text="Start Redirect")

    def redirectWorker(self):
        in_chat = self.in_channel_var.get().strip()
        out_chat = self.out_channel_var.get().strip()
        try:
            start_id = self.start_msg_var.get()
            end_id = self.end_msg_var.get()
        except:
            self.log("error: message ids must be integers.")
            self.root.after(0, self.toggleRedirect)
            return

        if not in_chat or not out_chat:
            self.log("error: input and output channel ids are required.")
            self.root.after(0, self.toggleRedirect)
            return

        self.log(f"starting redirect from id {start_id} to {end_id}...")

        for msg_id in range(start_id, end_id + 1):
            if not self.redirecting:
                self.log("redirect stopped by user.")
                break
            
            payload = {
                "chat_id": out_chat,
                "from_chat_id": in_chat,
                "message_id": msg_id
            }
            
            result = self.callApi("forwardMessage", payload)
            
            if result and result.get("ok"):
                new_id = result["result"]["message_id"]
                self.log(f"success: forwarded msg id {msg_id} -> new id: {new_id}")
            else:
                err = result.get('description', 'unknown error') if result else 'network error'
                self.log(f"failed msg id {msg_id}: {err}")

            time.sleep(self.rate_slider.get())
        
        if self.redirecting:
            self.log("redirect completed.")
            self.root.after(0, self.toggleRedirect)

    def getBotInfo(self):
        def worker():
            res = self.callApi("getMe")
            if res and res.get("ok"):
                info = res["result"]
                self.log(f"bot info: id: {info.get('id')}, name: {info.get('first_name')}, username: @{info.get('username')}")
            else:
                err = res.get('description', 'failed') if res else 'network error'
                self.log(f"failed to get bot info: {err}")
        threading.Thread(target=worker, daemon=True).start()

    def checkUpdates(self):
        def worker():
            res = self.callApi("getUpdates")
            if res and res.get("ok"):
                updates = res["result"]
                self.log(f"getupdates success! found {len(updates)} unhandled updates.")
            elif res and res.get("error_code") == 409:
                self.log("getupdates failed: conflict (webhook is active). fetching webhook info...")
                wh_res = self.callApi("getWebhookInfo")
                if wh_res and wh_res.get("ok"):
                    wh_info = wh_res["result"]
                    self.log(f"webhook info: url: {wh_info.get('url')}, pending updates: {wh_info.get('pending_update_count')}")
            else:
                err = res.get('description', 'failed') if res else 'network error'
                self.log(f"getupdates error: {err}")
        threading.Thread(target=worker, daemon=True).start()

    def manageWebhook(self):
        def worker():
            url = self.webhook_var.get().strip()
            if not url:
                res = self.callApi("deleteWebhook")
                if res and res.get("ok"):
                    self.log("webhook deleted successfully.")
                else:
                    self.log(f"failed to delete webhook: {res.get('description') if res else 'error'}")
            else:
                res = self.callApi("setWebhook", {"url": url})
                if res and res.get("ok"):
                    self.log(f"webhook set successfully to: {url}")
                else:
                    self.log(f"failed to set webhook: {res.get('description') if res else 'error'}")
        threading.Thread(target=worker, daemon=True).start()

    def sendMessage(self):
        target = self.target_chat_var.get().strip()
        text = self.send_msg_text.get("1.0", tk.END).strip()

        if not target or not text:
            self.log("error: target chat id and message text are required.")
            return

        def worker():
            res = self.callApi("sendMessage", {"chat_id": target, "text": text})
            if res and res.get("ok"):
                msg_id = res["result"]["message_id"]
                self.log(f"message sent to {target} | message id: {msg_id}")
                self.root.after(0, lambda: self.send_msg_text.delete("1.0", tk.END))
            else:
                err = res.get('description', 'failed') if res else 'network error'
                self.log(f"failed to send message: {err}")
        threading.Thread(target=worker, daemon=True).start()

    def toggleListen(self):
        if not self.listening:
            self.listening = True
            self.btn_listen.config(text="Stop Listening")
            threading.Thread(target=self.listenWorker, daemon=True).start()
        else:
            self.listening = False
            self.btn_listen.config(text="Start Listening to Chat")

    def listenWorker(self):
        self.log("started listening for messages... (ensure no webhook is active!)")
        while self.listening:
            payload = {"timeout": 10}
            if self.last_update_id:
                payload["offset"] = self.last_update_id + 1
            
            res = self.callApi("getUpdates", payload)
            
            if res and res.get("ok"):
                for update in res["result"]:
                    self.last_update_id = update["update_id"]
                    msg = update.get("message") or update.get("channel_post")
                    if msg:
                        user = "unknown"
                        if "from" in msg:
                            user = msg["from"].get("username") or msg["from"].get("first_name", "user")
                        elif "chat" in msg and msg["chat"].get("type") == "channel":
                            user = msg["chat"].get("title", "channel")
                        
                        text = msg.get("text", "[non-text message]")
                        self.log(f"[@{user}]: {text}")
            elif res and res.get("error_code") == 409:
                self.log("error: cannot listen. a webhook is active. remove it in tab 2.")
                self.root.after(0, self.toggleListen)
                break
            
            time.sleep(self.rate_slider.get())

if __name__ == "__main__":
    root = tk.Tk()
    app = main(root)
    root.mainloop()
