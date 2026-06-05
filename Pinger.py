import customtkinter as ctk
from ping3 import ping
import threading
import time
import requests
from PIL import Image
from io import BytesIO

# 🔗 FIREBASE
FIREBASE_URL = "https://losfasterlogins-default-rtdb.firebaseio.com/users"
LOGS_URL = "https://losfasterlogins-default-rtdb.firebaseio.com/logs"

# 🌐 IMAGENESimport customtkinter as ctk
from ping3 import ping
import threading
import time
import requests
from PIL import Image
from io import BytesIO

# 🔗 FIREBASE
FIREBASE_URL = "https://losfasterlogins-default-rtdb.firebaseio.com/users"

# 🌐 IMAGENES
IMG_LOGIN_URL = "https://i.wpfc.ml/gs/ssg625.png"
IMG_PING_URL = "https://i.wpfc.ml/gs/sslpx7.png"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.geometry("340x330")
app.title("LosFaster Pinger")
app.resizable(False, False)

running = False
current_user = ""

# -------- CARGAR IMÁGENES --------
def cargar_imagen(url, ancho, alto):
    try:
        response = requests.get(url, timeout=5)
        img = Image.open(BytesIO(response.content))
        return ctk.CTkImage(light_image=img, dark_image=img, size=(ancho, alto))
    except:
        return None

banner_login_img = cargar_imagen(IMG_LOGIN_URL, 340, 95)
banner_ping_img = cargar_imagen(IMG_PING_URL, 600, 110)

# -------- LOGS FIREBASE --------
def enviar_log(usuario, estado):
    try:
        ip = requests.get("https://api.ipify.org?format=json", timeout=5).json()["ip"]
    except:
        ip = "unknown"

    data = {
        "user": usuario,
        "ip": ip,
        "estado": estado
    }

    requests.post(f"{LOGS_URL}.json", json=data)


# -------- LÓGICA IP TRACKER --------
def track_ip():
    ip = entry_track.get()
    if not ip:
        textbox_track.insert("end", "Introduce una IP válida.\n")
        return
    
    textbox_track.delete("0.0", "end")
    textbox_track.insert("end", f"Consultando IP: {ip}...\n")
    
    def fetch():
        try:
            res = requests.get(f"http://ip-api.com/json/{ip}", timeout=5).json()
            if res['status'] == 'success':
                txt = (f"🌐 IP: {res.get('query')}\n"
                       f"🌍 País: {res.get('country')}\n"
                       f"📍 Región: {res.get('regionName')}\n"
                       f"🏙️ Ciudad: {res.get('city')}\n"
                       f"🏢 ISP: {res.get('isp')}\n"
                       f"🗺️ Lat/Lon: {res.get('lat')}, {res.get('lon')}")
                textbox_track.delete("0.0", "end")
                textbox_track.insert("end", txt)
            else:
                textbox_track.insert("end", "Error: No se pudo localizar la IP.")
        except:
            textbox_track.insert("end", "Error de conexión.")
            
    threading.Thread(target=fetch, daemon=True).start()

# -------- LÓGICA PINGER --------
def logout():
    global current_user, running
    running = False
    panel_frame.pack_forget()
    app.geometry("340x330")
    user_entry.delete(0, 'end')
    pass_entry.delete(0, 'end')
    status_label.configure(text="")
    login_frame.pack(fill="both", expand=True)

def login():
    global current_user
    usuario = user_entry.get()
    password = pass_entry.get()
    try:
        res = requests.get(FIREBASE_URL + ".json")
        data = res.json()

        if data:
            for user, info in data.items():
                if user == usuario and info["pass"] == password:
                    current_user = user

                    # 🔥 LOG OK
                    enviar_log(usuario, "LOGIN_OK")

                    login_frame.pack_forget()
                    app.geometry("600x570")
                    panel_frame.pack(fill="both", expand=True)
                    user_label.configure(text=f"👤 {current_user}")
                    return

        # ❌ LOG FAIL
        enviar_log(usuario, "LOGIN_FAIL")

        status_label.configure(text="❌ Incorrecto", text_color="red")

    except:
        enviar_log(usuario, "ERROR_CONEXION")
        status_label.configure(text="⚠️ Error conexión", text_color="yellow")

def hacer_ping():
    global running
    if running: return
    running = True
    ip = entry_ip.get()
    if not ip:
        textbox.insert("end", "Introduce una IP válida.\n")
        running = False
        return
    seleccion = ping_menu.get()
    modo_infinito = (seleccion == "∞ Infinito")
    cantidad = 999999 if modo_infinito else int(seleccion)
    textbox.delete("0.0", "end")
    lbl_status_ping.configure(text=f"🌐 Escaneando {ip}...")
    def run():
        global running
        i = 0
        while i < cantidad:
            if not running: break
            try:
                res = ping(ip, timeout=1)
                if res:
                    ms = int(res * 1000)
                    textbox.insert("end", f" {i+1:<5} {ip:<22} 🟩 ONLINE {ms:>8}ms\n", "online")
                else:
                    textbox.insert("end", f" {i+1:<5} {ip:<22} 🟥 OFFLINE\n", "offline")
            except:
                textbox.insert("end", f" {i+1:<5} {ip:<22} ⚠️ ERROR\n", "error")
            textbox.see("end")
            i += 1
            time.sleep(0.4)
        if not running: lbl_status_ping.configure(text="🛑 Detenido")
        else: lbl_status_ping.configure(text="✨ Finalizado")
        running = False
    threading.Thread(target=run, daemon=True).start()

def detener():
    global running
    running = False

def limpiar_historial():
    textbox.delete("0.0", "end")

# -------- UI LOGIN --------
login_frame = ctk.CTkFrame(app, fg_color="#12161f", corner_radius=0)
login_frame.pack(fill="both", expand=True)
if banner_login_img: ctk.CTkLabel(login_frame, image=banner_login_img, text="").pack(side="top", fill="x")

form_frame = ctk.CTkFrame(login_frame, fg_color="transparent", border_color="#30363d", border_width=1, corner_radius=0)
form_frame.pack(fill="both", expand=True, padx=12, pady=(4, 12))
ctk.CTkLabel(form_frame, text="🔏  INICIAR SESIÓN", font=("Consolas", 12, "bold"), text_color="#58a6ff").pack(pady=(8, 2), anchor="w", padx=15)
user_entry = ctk.CTkEntry(form_frame, placeholder_text="Usuario", width=280, height=30, fg_color="#0d1117", border_color="#30363d", corner_radius=0, font=("Consolas", 12))
user_entry.pack(padx=15, pady=(0, 6))
pass_entry = ctk.CTkEntry(form_frame, placeholder_text="Contraseña", show="*", width=280, height=30, fg_color="#0d1117", border_color="#30363d", corner_radius=0, font=("Consolas", 12))
pass_entry.pack(padx=15, pady=(0, 12))
ctk.CTkButton(form_frame, text="▶  INGRESAR", width=280, height=35, fg_color="#58a6ff", hover_color="#1f6feb", text_color="#000000", font=("Consolas", 12, "bold"), corner_radius=0, command=login).pack(padx=15, pady=(0, 2))
status_label = ctk.CTkLabel(form_frame, text="", font=("Consolas", 10))
status_label.pack(pady=0)

# -------- PANEL DE CONTROL (CON TABS) --------
panel_frame = ctk.CTkFrame(app, fg_color="#0d1117", corner_radius=0)

if banner_ping_img: ctk.CTkLabel(panel_frame, image=banner_ping_img, text="").pack(side="top", fill="x")

# Barra de Sesión
session_bar = ctk.CTkFrame(panel_frame, fg_color="transparent", height=30)
session_bar.pack(fill="x", padx=20, pady=(10, 0))
user_label = ctk.CTkLabel(session_bar, text="👤 User", font=("Consolas", 13, "bold"), text_color="#8b949e")
user_label.pack(side="left")
btn_logout = ctk.CTkButton(session_bar, text="Cerrar sesión", width=100, height=24, fg_color="#21262d", hover_color="#30363d", text_color="#c9d1d9", font=("Consolas", 11), corner_radius=4, command=logout)
btn_logout.pack(side="right")

# SISTEMA DE PESTAÑAS
tabview = ctk.CTkTabview(panel_frame, fg_color="transparent", segmented_button_fg_color="#161b22", segmented_button_selected_color="#58a6ff")
tabview.pack(fill="both", expand=True, padx=20, pady=10)

# PESTAÑA 1: PINGER
tab_ping = tabview.add("Ping")

config_frame = ctk.CTkFrame(tab_ping, fg_color="#161b22", border_color="#30363d", border_width=1, corner_radius=6)
config_frame.pack(fill="x", pady=0)
ctk.CTkLabel(config_frame, text="Dirección IP o dominio:", font=("Consolas", 13, "bold"), text_color="#c9d1d9").pack(anchor="w", padx=20, pady=(15, 5))
input_row = ctk.CTkFrame(config_frame, fg_color="transparent")
input_row.pack(fill="x", padx=20, pady=(0, 10))
entry_ip = ctk.CTkEntry(input_row, placeholder_text="ej. 1.1.1.1", fg_color="#0d1117", border_color="#30363d", corner_radius=4, font=("Consolas", 13))
entry_ip.pack(side="left", fill="x", expand=True, padx=(0, 10))
btn_ping = ctk.CTkButton(input_row, text="▶ PING", width=80, height=35, fg_color="#58a6ff", hover_color="#1f6feb", text_color="#000000", font=("Consolas", 12, "bold"), corner_radius=4, command=hacer_ping)
btn_ping.pack(side="left", padx=(0, 5))
btn_stop = ctk.CTkButton(input_row, text="⏹ STOP", width=80, height=35, fg_color="#da3637", hover_color="#b62324", text_color="#ffffff", font=("Consolas", 12, "bold"), corner_radius=4, command=detener)
btn_stop.pack(side="left")

cantidad_row = ctk.CTkFrame(config_frame, fg_color="transparent")
cantidad_row.pack(fill="x", padx=20, pady=(0, 15))
ctk.CTkLabel(cantidad_row, text="Cantidad de pings:", font=("Consolas", 12), text_color="#8b949e").pack(side="left", padx=(0, 10))
ping_menu = ctk.CTkOptionMenu(cantidad_row, values=["16", "32", "64", "128", "256", "∞ Infinito"], width=120, height=28, fg_color="#21262d", button_color="#30363d", font=("Consolas", 11))
ping_menu.set("16")
ping_menu.pack(side="left")

results_frame = ctk.CTkFrame(tab_ping, fg_color="transparent")
results_frame.pack(fill="both", expand=True, pady=(10, 0))
status_action_row = ctk.CTkFrame(results_frame, fg_color="transparent")
status_action_row.pack(fill="x", pady=(0, 5))
lbl_status_ping = ctk.CTkLabel(status_action_row, text="💤 Esperando orden...", font=("Consolas", 12, "bold"), text_color="#58a6ff")
lbl_status_ping.pack(side="left")
btn_clear = ctk.CTkButton(status_action_row, text="🗑 Limpiar", width=120, height=26, fg_color="#21262d", hover_color="#30363d", text_color="#c9d1d9", font=("Consolas", 11), corner_radius=4, command=limpiar_historial)
btn_clear.pack(side="right")
textbox = ctk.CTkTextbox(results_frame, fg_color="#0d1117", border_color="#30363d", border_width=1, corner_radius=0, font=("Consolas", 11))
textbox.pack(fill="both", expand=True)
textbox.tag_config("online", foreground="#3ddc97")
textbox.tag_config("offline", foreground="#ff4c4c")
textbox.tag_config("error", foreground="#ffcc00")

# PESTAÑA 2: IP TRACKER
tab_track = tabview.add("IP Tracker")
ctk.CTkLabel(tab_track, text="Rastreador de IP", font=("Consolas", 13, "bold"), text_color="#58a6ff").pack(pady=10)
entry_track = ctk.CTkEntry(tab_track, placeholder_text="Ingresa IP (ej. 8.8.8.8)", fg_color="#0d1117", border_color="#30363d", corner_radius=4, font=("Consolas", 13))
entry_track.pack(fill="x", padx=10, pady=5)
ctk.CTkButton(tab_track, text="🔎 RASTREAR", fg_color="#58a6ff", text_color="black", command=track_ip).pack(pady=5)
textbox_track = ctk.CTkTextbox(tab_track, fg_color="#0d1117", border_color="#30363d", border_width=1, corner_radius=0, font=("Consolas", 12))
textbox_track.pack(fill="both", expand=True, padx=10, pady=10)

app.mainloop()