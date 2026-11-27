import ctypes
from ctypes import wintypes
import json
import math
import os
import customtkinter as ctk
from PIL import Image

# Configure CustomTkinter Theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

# Win32 API Bindings
hdc = ctypes.windll.user32.GetDC(0)
mag = ctypes.windll.magnification

class MAGCOLOREFFECT(ctypes.Structure):
    _fields_ = [("transform", ctypes.c_float * 25)]

class GAMMA_RAMP(ctypes.Structure):
    _fields_ = [("ramp", ctypes.c_ushort * 768)]

mag.MagInitialize.restype = wintypes.BOOL
mag.MagUninitialize.restype = wintypes.BOOL
mag.MagSetFullscreenColorEffect.argtypes = [ctypes.POINTER(MAGCOLOREFFECT)]
mag.MagSetFullscreenColorEffect.restype = wintypes.BOOL

CONFIG_FILE = os.path.join(os.path.dirname(__file__), "presets.json")


class CleanSlider(ctk.CTkFrame):
    """A clean, modern slider control replacing the legacy rocket graphic canvas."""
    def __init__(self, master, from_=0, to=100, command=None, is_float=False, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.from_val = float(from_)
        self.to_val = float(to)
        self.command = command
        self.is_float = is_float

        self.slider = ctk.CTkSlider(
            self,
            from_=self.from_val,
            to=self.to_val,
            command=self._on_slider_change,
            button_color="#38BDF8",
            button_hover_color="#0284C7",
            progress_color="#38BDF8",
            fg_color="#374151",
            height=16
        )
        self.slider.pack(fill="x", expand=True)

    def _on_slider_change(self, val):
        final_val = float(val) if self.is_float else round(float(val))
        if self.command:
            self.command(final_val)

    def set(self, val):
        self.slider.set(float(val))

    def get(self):
        val = self.slider.get()
        return float(val) if self.is_float else round(float(val))

    def configure(self, **kwargs):
        if "command" in kwargs:
            self.command = kwargs.pop("command")
        super().configure(**kwargs)


class ApolloDisplayStudio(ctk.CTk):
    # Professional dark UI color scheme
    BG_MAIN = "#0B0F17"
    BG_SIDEBAR = "#111827"
    BG_CARD = "#1F2937"
    BG_CARD_ACTIVE = "#374151"
    
    BORDER_COLOR = "#374151"
    ACCENT = "#38BDF8"
    ACCENT_HOVER = "#0284C7"
    
    TEXT_PRIMARY = "#F9FAFB"
    TEXT_MUTED = "#9CA3AF"
    
    BADGE_GOLD = "#F59E0B"
    BADGE_PURPLE = "#A855F7"
    DANGER = "#EF4444"

    def __init__(self):
        super().__init__()

        self.title("Apollo Display Studio")
        self.geometry("980x700")
        self.configure(fg_color=self.BG_MAIN)

        if not mag.MagInitialize():
            print("[E] Failed to initialize Windows Magnification API.")

        self.presets, self.default_preset = self.load_presets()
        self.current_preset = self.default_preset if self.default_preset in self.presets else list(self.presets.keys())[0]
        self.is_paused = False

        self.build_ui()
        self.load_preset(self.current_preset)

    def load_presets(self):
        defaults = {
            "Original": {"desc": "A clean starting point", "vib": 0, "sat": 100, "bright": 0, "contrast": 100, "gamma": 1.00, "temp": 0, "custom": False},
            "Colour boost": {"desc": "Vibrant colors without purple tinting", "vib": 25, "sat": 140, "bright": 0, "contrast": 104, "gamma": 1.00, "temp": 0, "custom": False},
            "Clarity": {"desc": "Crisp edges. Richer color.", "vib": 15, "sat": 120, "bright": 0, "contrast": 105, "gamma": 1.00, "temp": 0, "custom": False},
            "Cinema": {"desc": "Warm highlights. Deeper tones.", "vib": 12, "sat": 95, "bright": 0, "contrast": 114, "gamma": 1.00, "temp": 18, "custom": False}
        }
        default_preset = "Colour boost"
        
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    data = json.load(f)
                    if "presets" in data:
                        defaults.update(data["presets"])
                        default_preset = data.get("default_preset", default_preset)
                    else:
                        defaults.update(data)
            except Exception as e:
                print(f"[!] Config load error: {e}")
                
        return defaults, default_preset

    def save_presets_to_file(self):
        try:
            with open(CONFIG_FILE, "w") as f:
                json.dump({
                    "default_preset": self.default_preset,
                    "presets": self.presets
                }, f, indent=4)
        except Exception as e:
            print(f"[!] Config save error: {e}")

    def find_logo_path(self):
        search_dirs = [os.path.dirname(__file__), os.getcwd()]
        search_names = ["logo.jpg", "logo.png", "apollo.jpg", "apollo.png", "image_9d16a9.jpg", "image_9d1a87.png"]
        for d in search_dirs:
            for name in search_names:
                p = os.path.join(d, name)
                if os.path.exists(p):
                    return p
            try:
                for f in sorted(os.listdir(d), key=lambda x: os.path.getmtime(os.path.join(d, x)), reverse=True):
                    if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                        return os.path.join(d, f)
            except Exception:
                pass
        return None

    def build_ui(self):
        # Sidebar Frame
        self.sidebar = ctk.CTkFrame(self, width=260, fg_color=self.BG_SIDEBAR, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Brand Header
        brand_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand_frame.pack(fill="x", padx=16, pady=(16, 8))

        logo_path = self.find_logo_path()
        loaded_success = False

        if logo_path:
            try:
                pil_img = Image.open(logo_path)
                w, h = pil_img.size
                min_dim = min(w, h)
                left = (w - min_dim) // 2
                top = (h - min_dim) // 2
                square_img = pil_img.crop((left, top, left + min_dim, top + min_dim))
                
                self.logo_img = ctk.CTkImage(light_image=square_img, dark_image=square_img, size=(32, 32))
                logo_lbl = ctk.CTkLabel(brand_frame, image=self.logo_img, text="")
                logo_lbl.pack(side="left", padx=(0, 10))
                loaded_success = True
            except Exception as e:
                print(f"[!] Logo load error: {e}")

        if not loaded_success:
            # Modern vector display icon fallback
            canvas = ctk.CTkCanvas(brand_frame, width=32, height=32, bg=self.BG_SIDEBAR, highlightthickness=0)
            canvas.pack(side="left", padx=(0, 10))
            canvas.create_rectangle(2, 4, 30, 22, outline=self.ACCENT, width=2, fill=self.BG_CARD)
            canvas.create_line(16, 22, 16, 28, fill=self.ACCENT, width=2)
            canvas.create_line(10, 28, 22, 28, fill=self.ACCENT, width=2)

        text_brand = ctk.CTkFrame(brand_frame, fg_color="transparent")
        text_brand.pack(side="left", fill="x")
        ctk.CTkLabel(text_brand, text="APOLLO", font=("Segoe UI", 13, "bold"), text_color=self.TEXT_PRIMARY).pack(anchor="w")
        ctk.CTkLabel(text_brand, text="Display Studio", font=("Segoe UI", 9), text_color=self.TEXT_MUTED).pack(anchor="w")

        ctk.CTkLabel(self.sidebar, text="PRESETS", font=("Segoe UI", 10, "bold"), text_color=self.TEXT_MUTED).pack(anchor="w", padx=16, pady=(16, 6))

        self.preset_scroll = ctk.CTkScrollableFrame(self.sidebar, fg_color="transparent", label_text="")
        self.preset_scroll.pack(fill="both", expand=True, padx=8, pady=0)
        self.render_preset_cards()

        # Preset Actions Sidebar Footer
        btn_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        btn_frame.pack(fill="x", padx=12, pady=(10, 10))

        ctk.CTkButton(
            btn_frame, text="★ Set as Startup Preset", command=self.set_startup_preset,
            fg_color=self.BG_CARD, hover_color=self.BG_CARD_ACTIVE,
            text_color=self.BADGE_GOLD, border_color=self.BORDER_COLOR, border_width=1,
            height=30, font=("Segoe UI", 10, "bold")
        ).pack(fill="x", pady=(0, 4))

        self.update_btn = ctk.CTkButton(
            btn_frame, text="Update Active Preset", command=self.update_active_preset,
            fg_color=self.BG_CARD, hover_color=self.BG_CARD_ACTIVE,
            text_color=self.ACCENT, border_color=self.BORDER_COLOR, border_width=1,
            height=30, font=("Segoe UI", 10, "bold")
        )
        self.update_btn.pack(fill="x", pady=(0, 4))

        ctk.CTkButton(
            btn_frame, text="+ Save as New", command=self.save_as_new_preset,
            fg_color=self.ACCENT, hover_color=self.ACCENT_HOVER,
            text_color="#0F172A", height=30, font=("Segoe UI", 10, "bold")
        ).pack(fill="x", pady=(0, 4))

        sub_btn_frame = ctk.CTkFrame(btn_frame, fg_color="transparent")
        sub_btn_frame.pack(fill="x")

        self.rename_btn = ctk.CTkButton(
            sub_btn_frame, text="Rename", command=self.rename_preset,
            fg_color=self.BG_CARD, hover_color=self.BG_CARD_ACTIVE,
            text_color=self.TEXT_PRIMARY, height=26, font=("Segoe UI", 10), width=110
        )
        self.rename_btn.pack(side="left", expand=True, padx=(0, 2))

        self.delete_btn = ctk.CTkButton(
            sub_btn_frame, text="Delete", command=self.delete_preset,
            fg_color=self.BG_CARD, hover_color=self.BG_CARD_ACTIVE,
            text_color=self.DANGER, height=26, font=("Segoe UI", 10), width=110
        )
        self.delete_btn.pack(side="right", expand=True, padx=(2, 0))

        ctk.CTkLabel(self.sidebar, text="Saved to presets.json", font=("Segoe UI", 9), text_color=self.TEXT_MUTED).pack(pady=(4, 12))

        # Main Workspace
        self.main_frame = ctk.CTkFrame(self, fg_color=self.BG_MAIN, corner_radius=0)
        self.main_frame.pack(side="right", fill="both", expand=True, padx=28, pady=20)

        ctk.CTkLabel(self.main_frame, text="Display Controls", font=("Segoe UI", 20, "bold"), text_color=self.TEXT_PRIMARY).pack(anchor="w")
        ctk.CTkLabel(self.main_frame, text="Adjust brightness, contrast, and color balance for your setup.", font=("Segoe UI", 11), text_color=self.TEXT_MUTED).pack(anchor="w", pady=(2, 16))

        # Status & Toggle Header Card
        output_box = ctk.CTkFrame(self.main_frame, fg_color=self.BG_CARD, border_color=self.BORDER_COLOR, border_width=1, corner_radius=8, height=52)
        output_box.pack(fill="x", pady=(0, 16))
        output_box.pack_propagate(False)

        info_sub = ctk.CTkFrame(output_box, fg_color="transparent")
        info_sub.pack(side="left", padx=16)
        ctk.CTkLabel(info_sub, text="DESKTOP OUTPUT", font=("Segoe UI", 8, "bold"), text_color=self.ACCENT).pack(anchor="w")
        ctk.CTkLabel(info_sub, text="All connected displays", font=("Segoe UI", 11, "bold"), text_color=self.TEXT_PRIMARY).pack(anchor="w")

        self.live_switch = ctk.CTkSwitch(output_box, text="Live adjustments", font=("Segoe UI", 11), text_color=self.TEXT_PRIMARY, progress_color=self.ACCENT, button_color="#FFFFFF")
        self.live_switch.pack(side="right", padx=16)
        self.live_switch.select()

        self.preset_title_lbl = ctk.CTkLabel(self.main_frame, text=self.current_preset, font=("Segoe UI", 14, "bold"), text_color=self.ACCENT)
        self.preset_title_lbl.pack(anchor="w", pady=(0, 8))

        # Sliders Container
        slider_card = ctk.CTkFrame(self.main_frame, fg_color=self.BG_CARD, border_color=self.BORDER_COLOR, border_width=1, corner_radius=8)
        slider_card.pack(fill="x", pady=0, ipadx=10, ipady=10)

        self.sliders = {}
        self.entries = {}

        self.add_slider_row(slider_card, "Color vibrance", "vib", 0, 100)
        self.add_slider_row(slider_card, "Saturation", "sat", 0, 400)
        self.add_slider_row(slider_card, "Brightness", "bright", -50, 50)
        self.add_slider_row(slider_card, "Contrast", "contrast", 0, 200)
        self.add_slider_row(slider_card, "Gamma", "gamma", 0.50, 2.00, is_float=True)
        self.add_slider_row(slider_card, "Temperature", "temp", 0, 100)

        ctk.CTkLabel(self.main_frame, text="Vibrance adds global boost. Gamma requires display-driver support (SDR desktop & borderless games).", font=("Segoe UI", 9), text_color=self.TEXT_MUTED).pack(anchor="w", pady=(10, 0))

        # Bottom Bar
        bottom_bar = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        bottom_bar.pack(fill="x", side="bottom", pady=(15, 0))

        self.status_lbl = ctk.CTkLabel(bottom_bar, text="", font=("Segoe UI", 9), text_color=self.TEXT_MUTED, justify="left")
        self.status_lbl.pack(side="left")

        ctk.CTkButton(bottom_bar, text="Apply look", command=self.apply_look, fg_color=self.ACCENT, hover_color=self.ACCENT_HOVER, text_color="#0F172A", font=("Segoe UI", 11, "bold"), height=32, width=100).pack(side="right", padx=(5, 0))
        self.pause_btn = ctk.CTkButton(bottom_bar, text="Pause", command=self.toggle_pause, fg_color=self.BG_CARD, hover_color=self.BG_CARD_ACTIVE, text_color=self.TEXT_PRIMARY, font=("Segoe UI", 11), height=32, width=70)
        self.pause_btn.pack(side="right", padx=5)
        ctk.CTkButton(bottom_bar, text="Reset to default", command=lambda: self.load_preset("Original"), fg_color=self.BG_CARD, hover_color=self.BG_CARD_ACTIVE, text_color=self.TEXT_PRIMARY, font=("Segoe UI", 11), height=32, width=110).pack(side="right", padx=5)

    def set_startup_preset(self):
        self.default_preset = self.current_preset
        self.save_presets_to_file()
        self.render_preset_cards()
        self.status_lbl.configure(text=f"• Active & Set as Startup · {self.current_preset}")

    def render_preset_cards(self):
        for widget in self.preset_scroll.winfo_children():
            widget.destroy()

        for name, data in self.presets.items():
            is_active = (name == self.current_preset)
            is_default = (name == self.default_preset)
            is_custom = data.get("custom", False)
            bg_col = self.BG_CARD_ACTIVE if is_active else self.BG_CARD
            border_col = self.ACCENT if is_active else self.BORDER_COLOR

            card = ctk.CTkFrame(self.preset_scroll, fg_color=bg_col, border_color=border_col, border_width=1, corner_radius=6)
            card.pack(fill="x", pady=3, ipady=4)
            card.bind("<Button-1>", lambda e, n=name: self.select_preset(n))

            header_frame = ctk.CTkFrame(card, fg_color="transparent")
            header_frame.pack(fill="x", padx=10, pady=(4, 0))
            header_frame.bind("<Button-1>", lambda e, n=name: self.select_preset(n))

            title = ctk.CTkLabel(header_frame, text=name, font=("Segoe UI", 11, "bold"), text_color=self.ACCENT if is_active else self.TEXT_PRIMARY)
            title.pack(side="left")
            title.bind("<Button-1>", lambda e, n=name: self.select_preset(n))

            if is_default or is_custom:
                tag_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
                tag_frame.pack(side="right")

                if is_default:
                    d_tag = ctk.CTkLabel(tag_frame, text="STARTUP", font=("Segoe UI", 7, "bold"), text_color=self.BADGE_GOLD)
                    d_tag.pack(side="left", padx=(0, 4))
                    d_tag.bind("<Button-1>", lambda e, n=name: self.select_preset(n))

                if is_custom:
                    c_tag = ctk.CTkLabel(tag_frame, text="CUSTOM", font=("Segoe UI", 7, "bold"), text_color=self.BADGE_PURPLE)
                    c_tag.pack(side="left")
                    c_tag.bind("<Button-1>", lambda e, n=name: self.select_preset(n))

            desc = ctk.CTkLabel(card, text=data["desc"], font=("Segoe UI", 9), text_color=self.TEXT_MUTED)
            desc.pack(anchor="w", padx=10, pady=(0, 4))
            desc.bind("<Button-1>", lambda e, n=name: self.select_preset(n))

    def add_slider_row(self, parent, label_text, key, from_val, to_val, is_float=False):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=10, pady=4)

        ctk.CTkLabel(row, text=label_text, font=("Segoe UI", 11), text_color=self.TEXT_PRIMARY, width=120, anchor="w").pack(side="left")

        entry = ctk.CTkEntry(row, width=54, height=26, font=("Segoe UI", 10), justify="center", fg_color=self.BG_MAIN, border_color=self.BORDER_COLOR, text_color=self.ACCENT)
        entry.pack(side="right", padx=(10, 0))
        self.entries[key] = entry

        slider = CleanSlider(row, from_=from_val, to=to_val, is_float=is_float)
        slider.pack(side="right", fill="x", expand=True, padx=10)
        self.sliders[key] = slider

        def on_slider(val):
            val_str = f"{val:.2f}" if is_float else f"{int(val)}"
            entry.delete(0, "end")
            entry.insert(0, val_str)
            if self.live_switch.get():
                self.apply_filter_engine()

        def on_entry(event):
            try:
                v = float(entry.get())
                slider.set(v)
                if self.live_switch.get():
                    self.apply_filter_engine()
            except ValueError:
                pass

        slider.configure(command=on_slider)
        entry.bind("<Return>", on_entry)

    def select_preset(self, name):
        self.current_preset = name
        self.render_preset_cards()
        self.load_preset(name)

    def load_preset(self, name):
        p = self.presets[name]
        self.preset_title_lbl.configure(text=name)
        
        for key in ["vib", "sat", "bright", "contrast", "gamma", "temp"]:
            val = p[key]
            self.sliders[key].set(val)
            self.entries[key].delete(0, "end")
            self.entries[key].insert(0, f"{val:.2f}" if key == "gamma" else f"{int(val)}")

        self.apply_filter_engine()
        startup_str = " (Startup Default)" if name == self.default_preset else ""
        self.status_lbl.configure(text=f"• Active{startup_str} · {name}")

    def apply_look(self):
        self.apply_filter_engine()

    def toggle_pause(self):
        self.is_paused = not self.is_paused
        if self.is_paused:
            self.pause_btn.configure(text="Resume", fg_color="#3B1219", text_color="#F87171")
            self.clear_engine()
        else:
            self.pause_btn.configure(text="Pause", fg_color=self.BG_CARD, text_color=self.TEXT_PRIMARY)
            self.apply_filter_engine()

    def update_active_preset(self):
        curr = self.current_preset
        if not self.presets[curr].get("custom", False):
            self.save_as_new_preset()
            return

        self.presets[curr]["vib"] = self.sliders["vib"].get()
        self.presets[curr]["sat"] = self.sliders["sat"].get()
        self.presets[curr]["bright"] = self.sliders["bright"].get()
        self.presets[curr]["contrast"] = self.sliders["contrast"].get()
        self.presets[curr]["gamma"] = self.sliders["gamma"].get()
        self.presets[curr]["temp"] = self.sliders["temp"].get()

        self.save_presets_to_file()
        self.render_preset_cards()

    def save_as_new_preset(self):
        dialog = ctk.CTkInputDialog(text="Enter new preset name:", title="Save Preset")
        name = dialog.get_input()
        if name:
            name = name.strip()
            if name:
                self.presets[name] = {
                    "desc": "Custom user preset",
                    "vib": self.sliders["vib"].get(),
                    "sat": self.sliders["sat"].get(),
                    "bright": self.sliders["bright"].get(),
                    "contrast": self.sliders["contrast"].get(),
                    "gamma": self.sliders["gamma"].get(),
                    "temp": self.sliders["temp"].get(),
                    "custom": True
                }
                self.save_presets_to_file()
                self.select_preset(name)

    def rename_preset(self):
        if not self.presets[self.current_preset].get("custom", False):
            return
        dialog = ctk.CTkInputDialog(text="Enter new name:", title="Rename Preset")
        new_name = dialog.get_input()
        if new_name:
            new_name = new_name.strip()
            if new_name and new_name not in self.presets:
                if self.default_preset == self.current_preset:
                    self.default_preset = new_name
                self.presets[new_name] = self.presets.pop(self.current_preset)
                self.save_presets_to_file()
                self.select_preset(new_name)

    def delete_preset(self):
        if not self.presets[self.current_preset].get("custom", False):
            return
        del self.presets[self.current_preset]
        if self.default_preset == self.current_preset:
            self.default_preset = "Colour boost"
        self.save_presets_to_file()
        fallback = self.default_preset if self.default_preset in self.presets else list(self.presets.keys())[0]
        self.select_preset(fallback)

    def apply_filter_engine(self):
        if self.is_paused:
            return

        vib = self.sliders["vib"].get() / 100.0
        sat_base = self.sliders["sat"].get() / 100.0
        sat_val = sat_base + (vib * 2.0)
        
        bright = self.sliders["bright"].get() / 100.0
        contrast = self.sliders["contrast"].get() / 100.0
        gamma = self.sliders["gamma"].get()
        temp = self.sliders["temp"].get() / 100.0

        r_gain = contrast * (1.0 + temp * 0.05)
        g_gain = contrast * (1.0 + temp * 0.01)
        b_gain = contrast * (1.0 - temp * 0.20)

        wr, wg, wb = 0.299, 0.587, 0.114

        m00 = ((1.0 - sat_val) * wr + sat_val) * r_gain
        m01 = ((1.0 - sat_val) * wr) * g_gain
        m02 = ((1.0 - sat_val) * wr) * b_gain

        m10 = ((1.0 - sat_val) * wg) * r_gain
        m11 = ((1.0 - sat_val) * wg + sat_val) * g_gain
        m12 = ((1.0 - sat_val) * wg) * b_gain

        m20 = ((1.0 - sat_val) * wb) * r_gain
        m21 = ((1.0 - sat_val) * wb) * g_gain
        m22 = ((1.0 - sat_val) * wb + sat_val) * b_gain

        off = (0.5 * (1.0 - contrast)) + bright

        matrix = [
            m00,  m01,  m02,  0.0, 0.0,
            m10,  m11,  m12,  0.0, 0.0,
            m20,  m21,  m22,  0.0, 0.0,
            0.0,  0.0,  0.0,  1.0, 0.0,
            off,  off,  off,  0.0, 1.0
        ]

        col_effect = MAGCOLOREFFECT()
        col_effect.transform = (ctypes.c_float * 25)(*matrix)
        mag.MagSetFullscreenColorEffect(ctypes.byref(col_effect))

        ramp_data = GAMMA_RAMP()
        for i in range(256):
            x = i / 255.0
            if gamma > 0 and x > 0:
                x = math.pow(x, 1.0 / gamma)
            val = int(max(0.0, min(1.0, x)) * 65535)
            ramp_data.ramp[i] = val
            ramp_data.ramp[i + 256] = val
            ramp_data.ramp[i + 512] = val
        ctypes.windll.gdi32.SetDeviceGammaRamp(hdc, ctypes.byref(ramp_data))

    def clear_engine(self):
        identity = [
            1.0, 0.0, 0.0, 0.0, 0.0,
            0.0, 1.0, 0.0, 0.0, 0.0,
            0.0, 0.0, 1.0, 0.0, 0.0,
            0.0, 0.0, 0.0, 1.0, 0.0,
            0.0, 0.0, 0.0, 0.0, 1.0
        ]
        col_effect = MAGCOLOREFFECT()
        col_effect.transform = (ctypes.c_float * 25)(*identity)
        mag.MagSetFullscreenColorEffect(ctypes.byref(col_effect))

        ramp_data = GAMMA_RAMP()
        for i in range(256):
            val = i * 257
            ramp_data.ramp[i] = val
            ramp_data.ramp[i + 256] = val
            ramp_data.ramp[i + 512] = val
        ctypes.windll.gdi32.SetDeviceGammaRamp(hdc, ctypes.byref(ramp_data))

    def on_close(self):
        self.clear_engine()
        mag.MagUninitialize()
        self.destroy()

if __name__ == "__main__":
    app = ApolloDisplayStudio()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()
