import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# ================== VERİTABANI BAĞLANTISI VE TABLOLAR ==================
import os
import sys

if getattr(sys, 'frozen', False):
    current_dir = os.path.dirname(sys.executable)
else:
    current_dir = os.path.dirname(os.path.abspath(__file__))

db_path = os.path.join(current_dir, "hastane.db")
db = sqlite3.connect(db_path)
cur = db.cursor()

# Tabloları oluşturma (Doktor şifresi, Teşhis/Reçete alanları ve Poliklinikler eklendi)
cur.execute("""CREATE TABLE IF NOT EXISTS hastalar(
    id INTEGER PRIMARY KEY,
    ad TEXT,
    tc TEXT UNIQUE,
    sifre TEXT
)""")

cur.execute("""CREATE TABLE IF NOT EXISTS doktorlar(
    id INTEGER PRIMARY KEY,
    ad TEXT,
    brans TEXT,
    saat TEXT,
    sifre TEXT DEFAULT '1234'
)""")

cur.execute("""CREATE TABLE IF NOT EXISTS randevular(
    id INTEGER PRIMARY KEY,
    hasta_tc TEXT,
    doktor_ad TEXT,
    brans TEXT,
    saat TEXT,
    durum TEXT DEFAULT 'Aktif',
    teshis TEXT DEFAULT '',
    recete TEXT DEFAULT ''
)""")
db.commit()

# Örnek Doktor Verilerini Güncelleme / Ekleme
cur.execute("SELECT COUNT(*) FROM doktorlar")
if cur.fetchone()[0] == 0:
    ornek_doktorlar = [
        ("Dr. Ahmet Yılmaz", "Dahiliye", "09:00 - 12:00", "1234"),
        ("Dr. Ayşe Kaya", "Göz Hastalıkları", "13:00 - 16:00", "1234"),
        ("Dr. Mehmet Demir", "Kardiyoloji", "10:00 - 15:00", "1234"),
        ("Dr. Canan Çetin", "Kulak Burun Boğaz", "09:00 - 13:00", "1234"),
        ("Dr. Mustafa Yıldız", "Pediatri (Çocuk)", "14:00 - 17:00", "1234"),
        ("Dr. Elif Kurt", "Ortopedi", "11:00 - 16:00", "1234")
    ]
    cur.executemany("INSERT INTO doktorlar(ad, brans, saat, sifre) VALUES(?,?,?,?)", ornek_doktorlar)
    db.commit()

# ================== RENK VE TEMA AYARLARI ==================
BG = "#0F172A"         # Derin Gece Mavisi
CARD = "#1E293B"       # Kart Arka Planı
PRIMARY = "#3B82F6"    # Modern Mavi
SUCCESS = "#10B981"    # Zümrüt Yeşili
DANGER = "#EF4444"     # Canlı Kırmızı
WARNING = "#F59E0B"    # Turuncu / Uyarı
TEXT = "#F8FAFC"       # Beyaza Yakın Gri
TEXT_MUTED = "#94A3B8" # İkincil Yazı Rengi

root = tk.Tk()
root.title("Akıllı Hastane Yönetim Sistemi - Gelişmiş Sürüm")
root.geometry("1280x820") # HATA BURADA DÜZELTİLDİ ("1280x820" yapıldı)
root.configure(bg=BG)

# Treeview (Tablo) Stil Ayarları
style = ttk.Style()
style.theme_use("default")
style.configure("Treeview", background=CARD, foreground=TEXT, rowheight=28, fieldbackground=CARD, bordercolor=BG, borderwidth=0)
style.map("Treeview", background=[("selected", PRIMARY)])
style.configure("Treeview.Heading", background="#334155", foreground=TEXT, font=("Segoe UI", 10, "bold"), relief="flat")

# Global Değişkenler
aktif_tc = ""
aktif_doktor_id = None

def temizle():
    for w in root.winfo_children():
        w.destroy()

# TC Kimlik Numarası Doğrulama (Sadece sayı ve en fazla 11 hane)
def tc_kontrol(S):
    if S.isdigit() and len(S) <= 11:
        return True
    elif S == "":
        return True
    else:
        return False
vcmd = (root.register(tc_kontrol), '%S')

# ================== ANA MENÜ ==================
def ana():
    temizle()
    header_frame = tk.Frame(root, bg=BG)
    header_frame.pack(pady=40)
    
    tk.Label(header_frame, text="🏥 AKILLI HASTANE", bg=BG, fg="#60A5FA", font=("Segoe UI", 36, "bold")).pack()
    tk.Label(header_frame, text="Yönetim, Otomasyon ve Doktor Teşhis Sistemi", bg=BG, fg=TEXT_MUTED, font=("Segoe UI", 12)).pack(pady=5)

    menu_card = tk.Frame(root, bg=CARD, bd=0, highlightbackground="#334155", highlightthickness=1, padx=40, pady=25)
    menu_card.pack(pady=10)

    btn_opts = {"font": ("Segoe UI", 11, "bold"), "fg": "white", "width": 28, "height": 2, "bd": 0, "cursor": "hand2"}

    tk.Button(menu_card, text="👤 Hasta Girişi", command=hasta_giris, bg=PRIMARY, **btn_opts).pack(pady=8)
    tk.Button(menu_card, text="📝 Yeni Hasta Kaydı", command=kayit, bg=SUCCESS, **btn_opts).pack(pady=8)
    tk.Button(menu_card, text="🩺 Doktor Girişi", command=doktor_giris, bg=WARNING, **btn_opts).pack(pady=8)
    
    separator = tk.Frame(menu_card, height=1, width=250, bg="#334155")
    separator.pack(pady=12)
    
    tk.Button(menu_card, text="🔐 Personel / Admin Girişi", command=admin_giris, bg="#475569", **btn_opts).pack(pady=8)


# ================== HASTA KAYIT PANELİ ==================
def kayit():
    temizle()
    frame = tk.Frame(root, bg=CARD, padx=40, pady=30, bd=0, highlightbackground="#334155", highlightthickness=1)
    frame.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(frame, text="Yeni Hasta Kaydı", bg=CARD, fg=TEXT, font=("Segoe UI", 20, "bold")).pack(pady=(0, 15))

    ad = tk.Entry(frame, width=35, font=("Segoe UI", 11), bg=BG, fg=TEXT, insertbackground=TEXT, bd=0, highlightthickness=1, highlightbackground="#334155")
    tc = tk.Entry(frame, width=35, font=("Segoe UI", 11), bg=BG, fg=TEXT, insertbackground=TEXT, bd=0, highlightthickness=1, highlightbackground="#334155", validate="key", validatecommand=vcmd)
    sf1 = tk.Entry(frame, width=35, font=("Segoe UI", 11), bg=BG, fg=TEXT, insertbackground=TEXT, show="*", bd=0, highlightthickness=1, highlightbackground="#334155")
    sf2 = tk.Entry(frame, width=35, font=("Segoe UI", 11), bg=BG, fg=TEXT, insertbackground=TEXT, show="*", bd=0, highlightthickness=1, highlightbackground="#334155")

    for yazi, alan in [("Ad Soyad", ad), ("TC Kimlik Numarası (11 Hane)", tc), ("Şifre", sf1), ("Şifre Tekrar", sf2)]:
        tk.Label(frame, text=yazi, bg=CARD, fg=TEXT_MUTED, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(8, 2))
        alan.pack(pady=(0, 8), ipady=6)

    def ekle():
        if not ad.get() or not tc.get() or not sf1.get() or not sf2.get():
            messagebox.showwarning("Uyarı", "Lütfen tüm alanları eksiksiz doldurun!")
            return
        if len(tc.get()) != 11:
            messagebox.showwarning("Uyarı", "TC Kimlik numarası tam olarak 11 hane olmalıdır!")
            return
        if sf1.get() != sf2.get():
            messagebox.showerror("Hata", "Girdiğiniz şifreler birbiriyle eşleşmiyor!")
            return
        try:
            cur.execute("INSERT INTO hastalar(ad, tc, sifre) VALUES(?,?,?)", (ad.get(), tc.get(), sf1.get()))
            db.commit()
            messagebox.showinfo("Başarılı", "Kaydınız başarıyla oluşturuldu. Giriş yapabilirsiniz.")
            ana()
        except sqlite3.IntegrityError:
            messagebox.showerror("Hata", "Bu TC Kimlik numarası zaten sistemde kayıtlı!")

    tk.Button(frame, text="Kayıt Ol", command=ekle, bg=SUCCESS, fg="white", font=("Segoe UI", 11, "bold"), width=35, height=2, bd=0, cursor="hand2").pack(pady=15)
    tk.Button(frame, text="⬅ Ana Menüye Dön", command=ana, bg=CARD, fg=TEXT_MUTED, font=("Segoe UI", 10, "underline"), bd=0, cursor="hand2").pack()


# ================== HASTA GİRİŞ PANELİ ==================
def hasta_giris():
    temizle()
    frame = tk.Frame(root, bg=CARD, padx=40, pady=40, bd=0, highlightbackground="#334155", highlightthickness=1)
    frame.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(frame, text="Hasta Girişi", bg=CARD, fg=TEXT, font=("Segoe UI", 20, "bold")).pack(pady=(0, 20))

    tc = tk.Entry(frame, width=35, font=("Segoe UI", 11), bg=BG, fg=TEXT, insertbackground=TEXT, bd=0, highlightthickness=1, highlightbackground="#334155", validate="key", validatecommand=vcmd)
    sf = tk.Entry(frame, width=35, font=("Segoe UI", 11), bg=BG, fg=TEXT, insertbackground=TEXT, show="*", bd=0, highlightthickness=1, highlightbackground="#334155")

    tk.Label(frame, text="TC Kimlik Numarası", bg=CARD, fg=TEXT_MUTED, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 2))
    tc.pack(pady=(0, 10), ipady=6)

    tk.Label(frame, text="Şifre", bg=CARD, fg=TEXT_MUTED, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 2))
    sf.pack(pady=(0, 10), ipady=6)

    def giris():
        global aktif_tc
        cur.execute("SELECT * FROM hastalar WHERE tc=? AND sifre=?", (tc.get(), sf.get()))
        if cur.fetchone():
            aktif_tc = tc.get()
            hasta_panel()
        else:
            messagebox.showerror("Hata", "TC Kimlik numarası veya şifre hatalı!")

    tk.Button(frame, text="Giriş Yap", command=giris, bg=PRIMARY, fg="white", font=("Segoe UI", 11, "bold"), width=35, height=2, bd=0, cursor="hand2").pack(pady=20)
    tk.Button(frame, text="⬅ Ana Menüye Dön", command=ana, bg=CARD, fg=TEXT_MUTED, font=("Segoe UI", 10, "underline"), bd=0, cursor="hand2").pack()


# ================== HASTA RANDEVU ALMA VE GEÇMİŞ PANELİ ==================
def hasta_panel():
    temizle()
    cur.execute("SELECT ad FROM hastalar WHERE tc=?", (aktif_tc,))
    hasta_adi = cur.fetchone()[0]

    top_bar = tk.Frame(root, bg=CARD, padx=20, pady=15)
    top_bar.pack(fill="x")
    
    tk.Label(top_bar, text="🩺 Hasta Randevu Yönetim Paneli", bg=CARD, fg="#60A5FA", font=("Segoe UI", 16, "bold")).pack(side="left")
    tk.Label(top_bar, text=f"Kullanıcı: {hasta_adi}", bg=CARD, fg=TEXT_MUTED, font=("Segoe UI", 11, "italic")).pack(side="right")

    main_frame = tk.Frame(root, bg=BG, padx=30, pady=10)
    main_frame.pack(fill="both", expand=True)

    # 1. POLİKLİNİK FİLTRELEME VE DOKTOR SEÇİMİ
    filter_frame = tk.Frame(main_frame, bg=BG)
    filter_frame.pack(fill="x", pady=(0, 5))

    tk.Label(filter_frame, text="1. Poliklinik Seçin:", bg=BG, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(side="left", padx=(0, 10))
    
    cur.execute("SELECT DISTINCT brans FROM doktorlar")
    branslar = ["Tümü"] + [r[0] for r in cur.fetchall()]
    
    combo_brans = ttk.Combobox(filter_frame, values=branslar, state="readonly", font=("Segoe UI", 10))
    combo_brans.current(0)
    combo_brans.pack(side="left", padx=5)

    tree_doktor = ttk.Treeview(main_frame, columns=("id", "ad", "brans", "saat"), show="headings", height=4)
    tree_doktor.heading("id", text="ID")
    tree_doktor.heading("ad", text="Doktor Adı")
    tree_doktor.heading("brans", text="Branş / Poliklinik")
    tree_doktor.heading("saat", text="Çalışma Saatleri")
    tree_doktor.column("id", width=40, anchor="center")
    tree_doktor.pack(fill="x", pady=5)

    def doktor_listele(event=None):
        for item in tree_doktor.get_children():
            tree_doktor.delete(item)
        secili_brans = combo_brans.get()
        if secili_brans == "Tümü":
            cur.execute("SELECT id, ad, brans, saat FROM doktorlar")
        else:
            cur.execute("SELECT id, ad, brans, saat FROM doktorlar WHERE brans=?", (secili_brans,))
        for row in cur.fetchall():
            tree_doktor.insert("", tk.END, values=row)

    combo_brans.bind("<<ComboboxSelected>>", doktor_listele)
    doktor_listele()

    # 2. SAAT SLOTU SEÇİM ALANI
    slot_frame = tk.Frame(main_frame, bg=CARD, padx=10, pady=10, bd=1, relief="solid", highlightbackground="#334155")
    slot_frame.pack(fill="x", pady=5)
    tk.Label(slot_frame, text="2. Uygun Randevu Saati Seçin:", bg=CARD, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(side="left", padx=(0, 10))
    
    saat_slotlari = ["09:00", "09:30", "10:00", "10:30", "11:00", "11:30", "13:00", "13:30", "14:00", "14:30", "15:00", "15:30", "16:00", "16:30"]
    combo_saat = ttk.Combobox(slot_frame, values=saat_slotlari, state="readonly", font=("Segoe UI", 10), width=15)
    combo_saat.pack(side="left")

    def randevu_al():
        secili = tree_doktor.selection()
        if not secili:
            messagebox.showwarning("Uyarı", "Lütfen tablodan bir doktor seçin!")
            return
        if not combo_saat.get():
            messagebox.showwarning("Uyarı", "Lütfen bir randevu saati seçin!")
            return
        
        degerler = tree_doktor.item(secili[0])['values']
        doc_ad, doc_brans, secili_saat = degerler[1], degerler[2], combo_saat.get()

        # Akıllı Randevu Çakışma Kontrolü
        cur.execute("SELECT * FROM randevular WHERE doktor_ad=? AND saat=? AND durum='Aktif'", (doc_ad, secili_saat))
        if cur.fetchone():
            messagebox.showerror("Hata", f"{doc_ad} için seçtiğiniz {secili_saat} saati doludur!")
            return

        cur.execute("INSERT INTO randevular(hasta_tc, doktor_ad, brans, saat) VALUES(?,?,?,?)", (aktif_tc, doc_ad, doc_brans, secili_saat))
        db.commit()
        messagebox.showinfo("Başarılı", f"{doc_ad} ({doc_brans}) - Saat: {secili_saat} randevunuz onaylandı.")
        hasta_panel()

    tk.Button(slot_frame, text="🚀 Randevuyu Onayla ve Al", command=randevu_al, bg=SUCCESS, fg="white", font=("Segoe UI", 10, "bold"), padx=15, bd=0, cursor="hand2").pack(side="right")

    # 3. GÜNCEL VE GEÇMİŞ RANDEVULAR, REÇETELER
    tk.Label(main_frame, text="3. Randevularınız, Teşhis ve Reçete Geçmişiniz", bg=BG, fg=TEXT, font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(10, 2))
    
    tree_randevu = ttk.Treeview(main_frame, columns=("id", "ad", "brans", "saat", "durum", "teshis", "recete"), show="headings", height=5)
    tree_randevu.heading("id", text="No")
    tree_randevu.heading("ad", text="Doktor Adı")
    tree_randevu.heading("brans", text="Branş")
    tree_randevu.heading("saat", text="Saat")
    tree_randevu.heading("durum", text="Durum")
    tree_randevu.heading("teshis", text="Konulan Teşhis")
    tree_randevu.heading("recete", text="Yazılan Reçete")
    tree_randevu.column("id", width=40, anchor="center")
    tree_randevu.column("durum", width=80, anchor="center")
    tree_randevu.pack(fill="x", pady=5)

    cur.execute("SELECT id, doktor_ad, brans, saat, durum, teshis, recete FROM randevular WHERE hasta_tc=?", (aktif_tc,))
    for row in cur.fetchall():
        tree_randevu.insert("", tk.END, values=row)

    # Randevu İptal Etme
    def hasta_randevu_iptal():
        secili = tree_randevu.selection()
        if not secili:
            messagebox.showwarning("Uyarı", "Lütfen iptal etmek istediğiniz aktif randevuyu seçin!")
            return
        r_verisi = tree_randevu.item(secili[0])['values']
        r_id, r_durum = r_verisi[0], r_verisi[4]

        if r_durum != "Aktif":
            messagebox.showwarning("Uyarı", "Sadece 'Aktif' durumdaki randevuları iptal edebilirsiniz!")
            return

        if messagebox.askyesno("Onay", "Bu randevuyu iptal etmek istediğinize emin misiniz?"):
            cur.execute("UPDATE randevular SET durum='Hasta İptal' WHERE id=?", (r_id,))
            db.commit()
            messagebox.showinfo("Başarılı", "Randevunuz başarıyla iptal edildi.")
            hasta_panel()

    tk.Button(main_frame, text="❌ Seçili Randevumu İptal Et", command=hasta_randevu_iptal, bg=DANGER, fg="white", font=("Segoe UI", 10, "bold"), padx=15, pady=5, bd=0, cursor="hand2").pack(pady=5, anchor="w")
    tk.Button(main_frame, text="🚪 Sistemden Güvenli Çıkış Yap", command=ana, bg="#475569", fg="white", font=("Segoe UI", 10, "bold"), padx=20, pady=6, bd=0, cursor="hand2").pack(pady=5, side="bottom")


# ================== DOKTOR GİRİŞ VE TEŞHİS PANELİ ==================
def doktor_giris():
    temizle()
    frame = tk.Frame(root, bg=CARD, padx=40, pady=40, bd=0, highlightbackground="#334155", highlightthickness=1)
    frame.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(frame, text="Doktor Giriş Paneli", bg=CARD, fg=TEXT, font=("Segoe UI", 20, "bold")).pack(pady=(0, 20))

    d_ad = tk.Entry(frame, width=35, font=("Segoe UI", 11), bg=BG, fg=TEXT, bd=0, highlightthickness=1, highlightbackground="#334155")
    d_sf = tk.Entry(frame, width=35, font=("Segoe UI", 11), bg=BG, fg=TEXT, show="*", bd=0, highlightthickness=1, highlightbackground="#334155")

    tk.Label(frame, text="Doktor Adı Soyadı (Örn: Dr. Ahmet Yılmaz)", bg=CARD, fg=TEXT_MUTED, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 2))
    d_ad.pack(pady=(0, 10), ipady=6)

    tk.Label(frame, text="Doktor Şifresi (Varsayılan: 1234)", bg=CARD, fg=TEXT_MUTED, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 2))
    d_sf.pack(pady=(0, 10), ipady=6)

    def d_gir():
        global aktif_doktor_id
        cur.execute("SELECT id FROM doktorlar WHERE ad=? AND sifre=?", (d_ad.get(), d_sf.get()))
        res = cur.fetchone()
        if res:
            aktif_doktor_id = res[0]
            doktor_panel()
        else:
            messagebox.showerror("Hata", "Doktor adı veya şifre hatalı!")

    tk.Button(frame, text="Sisteme Giriş", command=d_gir, bg=PRIMARY, fg="white", font=("Segoe UI", 11, "bold"), width=35, height=2, bd=0, cursor="hand2").pack(pady=20)
    tk.Button(frame, text="⬅ Geri Dön", command=ana, bg=CARD, fg=TEXT_MUTED, font=("Segoe UI", 10, "underline"), bd=0, cursor="hand2").pack()

def doktor_panel():
    temizle()
    cur.execute("SELECT ad, brans FROM doktorlar WHERE id=?", (aktif_doktor_id,))
    d_info = cur.fetchone()
    d_adi, d_brans = d_info[0], d_info[1]

    top_bar = tk.Frame(root, bg=CARD, padx=20, pady=15)
    top_bar.pack(fill="x")
    tk.Label(top_bar, text=f"🩺 {d_adi} - {d_brans} Hasta Muayene Ekranı", bg=CARD, fg=SUCCESS, font=("Segoe UI", 16, "bold")).pack(side="left")
    tk.Button(top_bar, text="⬅ Çıkış Yap", command=ana, bg=DANGER, fg="white", font=("Segoe UI", 10, "bold"), padx=15, bd=0, cursor="hand2").pack(side="right")

    panelframe = tk.Frame(root, bg=BG, padx=20, pady=15)
    panelframe.pack(fill="both", expand=True)

    sol_f = tk.Frame(panelframe, bg=BG)
    sol_f.pack(side="left", fill="both", expand=True, padx=(0, 10))

    tk.Label(sol_f, text="Bugün Randevusu Olan Hastalarınız", bg=BG, fg=TEXT, font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=2)
    tree_hastalarim = ttk.Treeview(sol_f, columns=("id", "hasta_tc", "saat", "durum"), show="headings")
    tree_hastalarim.heading("id", text="Randevu ID"); tree_hastalarim.heading("hasta_tc", text="Hasta TC"); tree_hastalarim.heading("saat", text="Randevu Saati"); tree_hastalarim.heading("durum", text="Durum")
    tree_hastalarim.pack(fill="both", expand=True)

    cur.execute("SELECT id, hasta_tc, saat, durum FROM randevular WHERE doktor_ad=? AND durum='Aktif'", (d_adi,))
    for row in cur.fetchall():
        tree_hastalarim.insert("", tk.END, values=row)

    sag_f = tk.Frame(panelframe, bg=CARD, padx=20, pady=20, bd=1, relief="solid", highlightbackground="#334155")
    sag_f.pack(side="right", fill="both", expand=True, padx=(10, 0))

    tk.Label(sag_f, text="Muayene, Teşhis ve Reçete Girişi", bg=CARD, fg=TEXT, font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(0, 15))
    
    tk.Label(sag_f, text="Konulan Teşhis / Klinik Rapor:", bg=CARD, fg=TEXT_MUTED, font=("Segoe UI", 10, "bold")).pack(anchor="w")
    txt_teshis = tk.Text(sag_f, height=5, bg=BG, fg=TEXT, bd=0, font=("Segoe UI", 10))
    txt_teshis.pack(fill="x", pady=5)

    tk.Label(sag_f, text="Yazılan İlaçlar / Reçete:", bg=CARD, fg=TEXT_MUTED, font=("Segoe UI", 10, "bold")).pack(anchor="w")
    txt_recete = tk.Text(sag_f, height=5, bg=BG, fg=TEXT, bd=0, font=("Segoe UI", 10))
    txt_recete.pack(fill="x", pady=5)

    def muayene_tamamla():
        secili = tree_hastalarim.selection()
        if not secili:
            messagebox.showwarning("Uyarı", "Lütfen muayene etmek istediğiniz hastayı soldan seçin!")
            return
        r_id = tree_hastalarim.item(secili[0])['values'][0]

        if not txt_teshis.get("1.0", tk.END).strip() or not txt_recete.get("1.0", tk.END).strip():
            messagebox.showwarning("Uyarı", "Lütfen teşhis ve reçete alanlarını doldurun!")
            return

        cur.execute("UPDATE randevular SET teshis=?, recete=?, durum='Tamamlandı' WHERE id=?", 
                    (txt_teshis.get("1.0", tk.END).strip(), txt_recete.get("1.0", tk.END).strip(), r_id))
        db.commit()
        messagebox.showinfo("Başarılı", "Muayene raporu sisteme kaydedildi.")
        doktor_panel()

    tk.Button(sag_f, text="💾 Muayeneyi Bitir ve Raporu Kaydet", command=muayene_tamamla, bg=SUCCESS, fg="white", font=("Segoe UI", 11, "bold"), height=2, bd=0, cursor="hand2").pack(fill="x", pady=15)


# ================== ADMİN PANELİ (KİLİTLENME VE BOŞ EKRAN HATASI DÜZELTİLDİ) ==================
def admin_panel():
    temizle()

    # Üst Bar (Her halükarda çizilmesi için en üste alındı)
    top_bar = tk.Frame(root, bg=CARD, padx=20, pady=15)
    top_bar.pack(fill="x")
    tk.Label(top_bar, text="🛠 Yönetici Giriş / Sistem Yönetim Paneli", bg=CARD, fg="#F59E0B", font=("Segoe UI", 16, "bold")).pack(side="left")
    tk.Button(top_bar, text="⬅ Ana Menüye Dön", command=ana, bg=PRIMARY, fg="white", font=("Segoe UI", 10, "bold"), padx=15, bd=0, cursor="hand2").pack(side="right")

    # VERİTABANI VERİLERİNİ GÜVENLİ ÇEKME (Boş veri kontrolü)
    try:
        cur.execute("SELECT COUNT(*) FROM hastalar")
        res_hasta = cur.fetchone()
        top_hasta = res_hasta[0] if res_hasta else 0
    except:
        top_hasta = 0

    try:
        cur.execute("SELECT COUNT(*) FROM randevular WHERE durum='Aktif'")
        res_aktif = cur.fetchone()
        top_aktif_r = res_aktif[0] if res_aktif else 0
    except:
        top_aktif_r = 0

    try:
        cur.execute("SELECT COUNT(*) FROM randevular WHERE durum='Tamamlandı'")
        res_tamam = cur.fetchone()
        top_b_muayene = res_tamam[0] if res_tamam else 0
    except:
        top_b_muayene = 0

    # METİNSEL İSTATİSTİK PANELI (DASHBOARD)
    dash_frame = tk.Frame(root, bg=BG, padx=20, pady=10)
    dash_frame.pack(fill="x")

    for baslik, veri, renk in [("Toplam Kayıtlı Hasta", top_hasta, PRIMARY), ("Bekleyen Aktif Randevu", top_aktif_r, WARNING), ("Tamamlanan Muayene", top_b_muayene, SUCCESS)]:
        card = tk.Frame(dash_frame, bg=CARD, padx=15, pady=8, bd=1, relief="solid", highlightbackground="#334155")
        card.pack(side="left", expand=True, fill="x", padx=5)
        tk.Label(card, text=baslik, bg=CARD, fg=TEXT_MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(card, text=str(veri), bg=CARD, fg=renk, font=("Segoe UI", 16, "bold")).pack(anchor="w")

    # Ana İçerik Alanı
    content_frame = tk.Frame(root, bg=BG, padx=20, pady=10)
    content_frame.pack(fill="both", expand=True)

    # 1. SÜTUN: DOKTOR İŞLEMLERİ
    left_frame = tk.Frame(content_frame, bg=BG)
    left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

    frame_ekle = tk.LabelFrame(left_frame, text=" Yeni Doktor Tanımlama ", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold"), padx=5, pady=5, bd=1, relief="solid")
    frame_ekle.pack(fill="x", pady=(0, 5))

    grid_container = tk.Frame(frame_ekle, bg=CARD)
    grid_container.pack(fill="x", padx=5, pady=5)

    ent_ad = tk.Entry(grid_container, width=12, font=("Segoe UI", 9), bg=BG, fg=TEXT, bd=0, highlightthickness=1, highlightbackground="#334155")
    ent_brans = tk.Entry(grid_container, width=12, font=("Segoe UI", 9), bg=BG, fg=TEXT, bd=0, highlightthickness=1, highlightbackground="#334155")
    ent_saat = tk.Entry(grid_container, width=12, font=("Segoe UI", 9), bg=BG, fg=TEXT, bd=0, highlightthickness=1, highlightbackground="#334155")

    tk.Label(grid_container, text="Ad Soyad:", bg=CARD, fg=TEXT_MUTED, font=("Segoe UI", 8, "bold")).grid(row=0, column=0, sticky="w")
    ent_ad.grid(row=1, column=0, padx=2, pady=2, ipady=3)
    tk.Label(grid_container, text="Branş:", bg=CARD, fg=TEXT_MUTED, font=("Segoe UI", 8, "bold")).grid(row=0, column=1, sticky="w")
    ent_brans.grid(row=1, column=1, padx=2, pady=2, ipady=3)
    tk.Label(grid_container, text="Saatler:", bg=CARD, fg=TEXT_MUTED, font=("Segoe UI", 8, "bold")).grid(row=0, column=2, sticky="w")
    ent_saat.grid(row=1, column=2, padx=2, pady=2, ipady=3)

    def doktor_kaydet():
        if not ent_ad.get() or not ent_brans.get() or not ent_saat.get():
            messagebox.showwarning("Uyarı", "Lütfen tüm doktor alanlarını doldurun!")
            return
        cur.execute("INSERT INTO doktorlar(ad, brans, saat) VALUES(?,?,?)", (ent_ad.get(), ent_brans.get(), ent_saat.get()))
        db.commit()
        messagebox.showinfo("Başarılı", "Doktor sisteme eklendi.")
        admin_panel()

    tk.Button(grid_container, text="➕ Ekle", command=doktor_kaydet, bg=SUCCESS, fg="white", font=("Segoe UI", 8, "bold"), bd=0, cursor="hand2").grid(row=1, column=3, padx=5, ipady=3)

    tree_doktorlar = ttk.Treeview(left_frame, columns=("id", "ad", "brans"), show="headings", height=10)
    tree_doktorlar.heading("id", text="ID"); tree_doktorlar.heading("ad", text="Doktor"); tree_doktorlar.heading("brans", text="Branş")
    tree_doktorlar.column("id", width=30, anchor="center")
    tree_doktorlar.pack(fill="both", expand=True)
    
    try:
        cur.execute("SELECT id, ad, brans FROM doktorlar")
        for row in cur.fetchall(): 
            tree_doktorlar.insert("", tk.END, values=row)
    except:
        pass

    def doktor_sil():
        secili = tree_doktorlar.selection()
        if not secili: return
        if messagebox.askyesno("Onay", "Seçili doktoru silmek istediğinize emin misiniz?"):
            cur.execute("DELETE FROM doktorlar WHERE id=?", (tree_doktorlar.item(secili[0])['values'][0],))
            db.commit()
            admin_panel()
            
    tk.Button(left_frame, text="🗑 Seçili Doktoru Sil", command=doktor_sil, bg=DANGER, fg="white", font=("Segoe UI", 9, "bold"), pady=4, bd=0, cursor="hand2").pack(fill="x", pady=2)

    # 2. SÜTUN: HASTA YÖNETİMİ
    center_frame = tk.Frame(content_frame, bg=BG)
    center_frame.pack(side="left", fill="both", expand=True, padx=10)

    tk.Label(center_frame, text="Kayıtlı Hastalar", bg=BG, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 5))
    tree_hastalar = ttk.Treeview(center_frame, columns=("id", "ad", "tc"), show="headings", height=12)
    tree_hastalar.heading("id", text="ID"); tree_hastalar.heading("ad", text="Ad Soyad"); tree_hastalar.heading("tc", text="TC No")
    tree_hastalar.column("id", width=40, anchor="center")
    tree_hastalar.pack(fill="both", expand=True)
    
    try:
        cur.execute("SELECT id, ad, tc FROM hastalar")
        for row in cur.fetchall(): 
            tree_hastalar.insert("", tk.END, values=row)
    except:
        pass

    def hasta_sil():
        secili = tree_hastalar.selection()
        if not secili: return
        h_verisi = tree_hastalar.item(secili[0])['values']
        if messagebox.askyesno("Kritik Onay", f"{h_verisi[1]} silinsin mi? (Tüm randevuları da silinir!)"):
            cur.execute("DELETE FROM randevular WHERE hasta_tc=?", (str(h_verisi[2]),))
            cur.execute("DELETE FROM hastalar WHERE id=?", (h_verisi[0],))
            db.commit()
            admin_panel()
            
    tk.Button(center_frame, text="🗑 Seçili Hastayı Sil", command=hasta_sil, bg=DANGER, fg="white", font=("Segoe UI", 9, "bold"), pady=4, bd=0, cursor="hand2").pack(fill="x", pady=2)

    # 3. SÜTUN: RANDEVU TAKİBİ
    right_frame = tk.Frame(content_frame, bg=BG)
    right_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))

    tk.Label(right_frame, text="Tüm Randevuların Durumu", bg=BG, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 5))
    tree_randevular = ttk.Treeview(right_frame, columns=("id", "tc", "doktor", "saat", "durum"), show="headings", height=12)
    tree_randevular.heading("id", text="ID"); tree_randevular.heading("tc", text="Hasta TC"); tree_randevular.heading("doktor", text="Doktor"); tree_randevular.heading("saat", text="Saat"); tree_randevular.heading("durum", text="Durum")
    tree_randevular.column("id", width=35, anchor="center")
    tree_randevular.pack(fill="both", expand=True)
    
    try:
        cur.execute("SELECT id, hasta_tc, doktor_ad, saat, durum FROM randevular")
        for row in cur.fetchall(): 
            tree_randevular.insert("", tk.END, values=row)
    except:
        pass

    def randevu_sil():
        secili = tree_randevular.selection()
        if not secili: return
        if messagebox.askyesno("Onay", "Randevuyu sistemden tamamen silmek istiyor musunuz?"):
            cur.execute("DELETE FROM randevular WHERE id=?", (tree_randevular.item(secili[0])['values'][0],))
            db.commit()
            admin_panel()
            
    tk.Button(right_frame, text="❌ Seçili Randevuyu İptal Et/Sil", command=randevu_sil, bg=WARNING, fg="white", font=("Segoe UI", 9, "bold"), pady=4, bd=0, cursor="hand2").pack(fill="x", pady=2)
              
# ================== ADMİN GİRİŞ PANELİ ==================
def admin_giris():
    temizle()
    frame = tk.Frame(root, bg=CARD, padx=40, pady=40, bd=0, highlightbackground="#334155", highlightthickness=1)
    frame.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(frame, text="Yönetici Girişi", bg=CARD, fg=TEXT, font=("Segoe UI", 20, "bold")).pack(pady=(0, 20))

    k = tk.Entry(frame, width=35, font=("Segoe UI", 11), bg=BG, fg=TEXT, bd=0, highlightthickness=1, highlightbackground="#334155")
    s = tk.Entry(frame, width=35, font=("Segoe UI", 11), bg=BG, fg=TEXT, show="*", bd=0, highlightthickness=1, highlightbackground="#334155")

    tk.Label(frame, text="Yönetici Kullanıcı Adı", bg=CARD, fg=TEXT_MUTED, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 2))
    k.pack(pady=(0, 10), ipady=6)

    tk.Label(frame, text="Şifre", bg=CARD, fg=TEXT_MUTED, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 2))
    s.pack(pady=(0, 10), ipady=6)

    def gir():
        if k.get() == "admin" and s.get() == "admin":
            admin_panel()
        else:
            messagebox.showerror("Hata", "Yönetici kimlik bilgileri geçersiz!")

    tk.Button(frame, text="Sisteme Giriş", command=gir, bg=PRIMARY, fg="white", font=("Segoe UI", 11, "bold"), width=35, height=2, bd=0, cursor="hand2").pack(pady=20)
    tk.Button(frame, text="⬅ Geri Dön", command=ana, bg=CARD, fg=TEXT_MUTED, font=("Segoe UI", 10, "underline"), bd=0, cursor="hand2").pack()

# Uygulamayı Başlat
ana()
root.mainloop()