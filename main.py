# -*- coding: utf-8 -*-
import os
import json
import sqlite3
from datetime import datetime

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.image import Image
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle

Window.softinput_mode = "below_target"

APP_TITLE = "سامانه ثبت بازدید میدانی"

COMMON_FIELDS = [
    ("نام واحد", "text"), ("نام مالک", "text"),
    ("شماره اشتراک واحد", "text"), ("شماره تماس", "text"),
    ("استان", "text"), ("شهرستان", "text"),
    ("امور منابع آب", "text"), ("محدوده مطالعاتی", "text"),
    ("کد محدوده مطالعاتی", "text"), ("کارشناس بازدید", "text"),
    ("آدرس", "text"), ("نزدیکترین منبع آبی", "text"),
    ("مساحت کل واحد (مترمربع)", "number"),
    ("مساحت فضای سبز (مترمربع)", "number"),
    ("وضعیت فعالیت", "choice")
]

WATER_FIELDS = [
    "نوع منبع تأمین آب", "نام/کلاسه منبع یا چاه",
    "وضعیت کنتور هوشمند", "دبی (لیتر بر ثانیه)",
    "مصرف بهداشتی (مترمکعب در روز)",
    "مصرف فرآیندی/دامی (مترمکعب در روز)",
    "مصرف فضای سبز (مترمکعب در روز)"
]

WASTEWATER_FIELDS = [
    "حجم فاضلاب بهداشتی (مترمکعب در روز)",
    "حجم فاضلاب فرآیندی/دامی (مترمکعب در روز)",
    "حجم فاضلاب فضای سبز (مترمکعب در روز)",
    "تصفیه‌خانه دارد؟", "نام/روش سیستم تصفیه",
    "ظرفیت اسمی تصفیه‌خانه (مترمکعب در روز)",
    "ظرفیت بهره‌برداری تصفیه‌خانه (مترمکعب در روز)",
    "نوع فرآیند تصفیه", "نحوه دفع/تخلیه",
    "منبع پذیرنده", "حوضچه تبخیر/نشتی/ایزوله",
    "استفاده مجدد یا بازچرخانی", "توضیحات فاضلاب"
]

WASTE_FIELDS = [
    "نوع پسماند", "مقدار تولید پسماند (کیلوگرم در روز)",
    "روش فرآوری/بازیافت", "روش دفع/ذخیره",
    "استفاده مجدد/فروش", "توضیحات پسماند"
]

LAB_FIELDS = [
    "تاریخ نمونه‌برداری", "نام آزمایشگاه",
    "محل نمونه‌برداری", "pH", "TSS (mg/L)",
    "TDS (mg/L)", "BOD5 (mg/L)", "COD (mg/L)",
    "DO (mg/L)", "EC (µS/cm)", "دما (°C)",
    "فسفر P (mg/L)", "نیتروژن N (mg/L)",
    "چربی و روغن (mg/L)", "سایر پارامترها/توضیحات"
]

LOCATION_KEYS = [
    "موقعیت واحد", "موقعیت چاه",
    "موقعیت خروجی فاضلاب/پساب",
    "موقعیت ورود به منبع پذیرنده"
]

CATEGORY_FIELDS = {
    "صنعت": {
        "مشخصات اختصاصی صنعت": [
            "نوع صنعت (فلزی/غیرفلزی/غذایی/شیمیایی-دارو/سلولزی/برق/نساجی/چرم/سایر)",
            "رده واحد آلاینده (1، 2 یا 3)", "تعداد شیفت کاری",
            "تعداد پرسنل (نفر)", "مواد اولیه",
            "نام محصولات", "تولید ماهانه و واحد",
            "مواد/پارامترهای حساس", "نزدیکترین شهر و فاصله (متر)",
            "نزدیکترین روستا و فاصله (متر)", "پست الکترونیک",
            "دورنمای واحد"
        ],
        "مدیریت پسماند صنعتی": [
            "نوع پسماند صنعتی (عادی/صنعتی/ویژه/سایر)",
            "منابع تولید پسماند", "ترکیب و حالت فیزیکی پسماند (جامد/نیمه‌جامد/مایع/گاز)",
            "مقدار تولید هر نوع پسماند (کیلوگرم در روز)",
            "بازیافت/فرآوری (خشک‌کردن/سوزاندن/بی‌خطرسازی/سایر)",
            "موقعیت واحد بازیافت/فرآوری", "روش دفع (روباز/دفن بهداشتی/ایزوله‌سازی/چاه تزریق/سایر)",
            "موقعیت محل دفع", "استفاده مجدد/انتقال/فروش",
            "توضیحات پسماند"
        ],
        "آزمایش‌های پسماند": [
            "تاریخ نمونه‌برداری پسماند", "آزمایشگاه معتمد پسماند",
            "پارامترهای آزمایش پسماند و مقادیر", "توضیحات آزمایش پسماند"
        ]
    },
    "معدن": {
        "مشخصات اختصاصی معدن": [
            "زیرگروه نوع معدن (فلزی/غیرفلزی/مصالح ساختمانی/سنگ تزئینی/سایر)",
            "نام ماده معدنی ۱", "نام ماده معدنی ۲", "نام ماده معدنی ۳",
            "روش استخراج (روباز/زیرزمینی/توضیحات)",
            "رده واحد آلاینده (1، 2 یا 3)", "تعداد شیفت کاری",
            "تعداد پرسنل (نفر)", "حجم ذخایر قطعی (تن)",
            "حجم ذخایر احتمالی (تن)", "استخراج سالانه اسمی (تن)",
            "استخراج سالانه واقعی (تن)",
            "نوع منبع تأمین آب معدن (چاه/چشمه/قنات/رودخانه/آب‌بند/سد/شبکه روستا/شبکه شهر/سایر)",
            "نام منبع آب معدن", "دبی منبع (لیتر بر ثانیه)",
            "کلاسه منبع/اشتراک شبکه شرب", "وضعیت کنتور هوشمند چاه",
            "مختصات منبع آب معدن"
        ],
        "مدیریت پسماند معدنی": [
            "نوع پسماند معدنی (عادی/معدنی/سایر)",
            "منابع تولید پسماند معدنی", "حالت فیزیکی پسماند",
            "مقدار تولید پسماند (کیلوگرم در روز)",
            "روش بازیافت/فرآوری (خشک‌کردن/سوزاندن/بی‌خطرسازی/سایر)",
            "موقعیت واحد بازیافت/فرآوری", "روش دفع (رهاسازی/روباز/دفن بهداشتی/ایزوله‌سازی/سایر)",
            "موقعیت محل دفع", "انتقال/فروش/استفاده مجدد",
            "توضیحات پسماند"
        ],
        "آزمایش‌های پسماند": [
            "تاریخ نمونه‌برداری پسماند", "آزمایشگاه معتمد پسماند",
            "پارامترهای آزمایش پسماند و مقادیر", "توضیحات آزمایش پسماند"
        ]
    },
    "دام و طیور": {
        "مشخصات اختصاصی دام و طیور": [
            "نوع واحد (صنعتی/سنتی)", "تعداد دام سنگین - گاو شیری",
            "تعداد دام سنگین - گاو گوشتی", "تعداد گاومیش",
            "تعداد شتر", "تعداد گوسفند داشتی", "تعداد گوسفند پرواری",
            "تعداد بز داشتی", "تعداد بز پرواری", "تعداد سایر دام‌ها",
            "تعداد جوجه‌کشی", "تعداد مرغ مادر", "تعداد مرغ گوشتی",
            "تعداد مرغ تخم‌گذار", "تعداد پولت تخم‌گذار", "تعداد شترمرغ",
            "تعداد بوقلمون", "تعداد بلدرچین", "تعداد کبک",
            "تعداد سایر طیور", "وضعیت فعالیت (فعال/غیرفعال/فصلی/دائمی)",
            "وضعیت مجوز (معتبر/منقضی/فاقد پروانه)",
            "ظرفیت تولید شیر (تن در سال)", "ظرفیت تولید گوشت (تن در سال)",
            "ظرفیت تولید تخم‌مرغ (تن در سال)", "تعداد پرسنل (نفر)",
            "تعداد دوش", "تعداد سرویس بهداشتی", "سایر مشخصات واحد"
        ],
        "مدیریت پسماند دام و طیور": [
            "نوع پسماند (عادی/خانگی/بقایای گیاهی/فضولات/سایر)",
            "مقدار تولید هر نوع پسماند (کیلوگرم در روز)",
            "فرآوری (خشک‌کردن/تولید کمپوست/سایر)",
            "موقعیت واحد فرآوری", "دفع/ذخیره (روباز/دفن بهداشتی/انبار/سایر)",
            "موقعیت محل دفع/ذخیره", "استفاده مجدد کشاورزی و فضای سبز",
            "انتقال/فروش", "توضیحات پسماند"
        ]
    },
    "کشتارگاه": {
        "مشخصات اختصاصی کشتارگاه": [
            "نوع واحد (صنعتی/نیمه‌صنعتی/سنتی)",
            "ظرفیت کشتار گاو (راس در روز)", "ظرفیت کشتار شتر (راس در روز)",
            "ظرفیت کشتار گوسفند (راس در روز)", "ظرفیت کشتار بز (راس در روز)",
            "ظرفیت کشتار سایر دام‌ها (راس در روز)",
            "ظرفیت کشتار مرغ (قطعه در روز)",
            "ظرفیت کشتار شترمرغ (قطعه در روز)",
            "ظرفیت کشتار بوقلمون (قطعه در روز)",
            "ظرفیت کشتار سایر طیور (قطعه در روز)",
            "وضعیت فعالیت (فعال/غیرفعال/فصلی/دائمی)",
            "ظرفیت تولید گوشت (کیلوگرم در روز)",
            "تعداد پرسنل ثابت", "تعداد پرسنل متغیر",
            "سایر توضیحات کشتارگاه"
        ],
        "مدیریت پسماند کشتارگاه": [
            "نوع پسماند (عادی/خانگی/خون/استخوان/ضایعات پروتئینی/فضولات/سایر)",
            "مقدار تولید هر نوع پسماند (کیلوگرم در روز)",
            "فرآوری (خشک‌کردن/کمپوست/تهیه پودر/سایر)",
            "موقعیت واحد فرآوری", "دفع/ذخیره (روباز/دفن بهداشتی/انبار/سایر)",
            "موقعیت محل دفع/ذخیره", "استفاده مجدد کشاورزی و فضای سبز",
            "انتقال/فروش", "توضیحات پسماند"
        ]
    }
}

CHOICES = ["فعال", "غیرفعال", "فصلی", "دائمی", "دارد", "ندارد",
           "صنعتی", "سنتی", "نیمه صنعتی", "معتبر", "منقضی", "فاقد پروانه"]


def to_jalali(dt=None):
    if dt is None:
        dt = datetime.now()
    gy, gm, gd = dt.year, dt.month, dt.day
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    gy2 = gy + 1 if gm > 2 else gy
    days = (355666 + 365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100
            + (gy2 + 399) // 400 + gd + g_d_m[gm - 1])
    jy = -1595 + 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm, jd = 1 + days // 31, 1 + days % 31
    else:
        jm, jd = 7 + (days - 186) // 30, 1 + (days - 186) % 30
    return f"{jy}/{jm:02d}/{jd:02d}"


def database_path(base_dir=None):
    """Return a writable app-private database path on Android and desktop."""
    base = base_dir or os.path.join(os.path.expanduser("~"), ".fieldvisitapp")
    os.makedirs(base, exist_ok=True)
    return os.path.join(base, "visits.db")


DB_PATH = database_path()


def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS visits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT,
                visit_date TEXT,
                created_at TEXT,
                data_json TEXT,
                locations_json TEXT
            )
        """)


def form_field_labels(category):
    labels = ["تاریخ بازدید (شمسی)"]
    labels.extend(label for label, _kind in COMMON_FIELDS)
    for section_fields in CATEGORY_FIELDS[category].values():
        labels.extend(section_fields)
    labels.extend(WATER_FIELDS)
    labels.extend(WASTEWATER_FIELDS)
    labels.extend(WASTE_FIELDS)
    labels.append("تعداد نمونه/آزمایش")
    labels.extend(LAB_FIELDS)
    labels.extend(["اقدامات انجام‌شده و سایر توضیحات",
                   "نام و شماره تماس فرد راهنما",
                   "مسیر عکس اول", "مسیر عکس دوم"])
    return labels


class VisitForm(BoxLayout):
    def __init__(self, category, on_save, on_back, **kwargs):
        super().__init__(orientation="vertical", spacing=6, padding=8, **kwargs)
        self.category = category
        self.on_save = on_save
        self.fields = []
        self._field_key_counts = {}
        self.locations = {key: None for key in LOCATION_KEYS}
        self.photo_paths = {"عکس اول": "", "عکس دوم": ""}
        self.photo_status = {}

        top = BoxLayout(size_hint_y=None, height=48, spacing=6)
        back_btn = Button(text="بازگشت", size_hint_x=0.3)
        back_btn.bind(on_release=lambda *a: on_back())
        title = Label(text=f"فرم بازدید: {category}", font_size="16sp",
                      halign="right", valign="middle")
        title.bind(size=title.setter("text_size", lambda *a: (title.width, None)))
        top.add_widget(back_btn)
        top.add_widget(title)
        self.add_widget(top)

        scroll = ScrollView()
        body = BoxLayout(orientation="vertical", spacing=6, padding=6,
                         size_hint_y=None)
        body.bind(minimum_height=body.setter("height"))

        self.add_section(body, "۱. مشخصات عمومی و واحد")
        self.add_field(body, "تاریخ بازدید (شمسی)", default=to_jalali())
        for label, kind in COMMON_FIELDS:
            self.add_field(body, label, kind)

        self.add_section(body, "۲. اطلاعات اختصاصی واحد")
        for section_name, section_fields in CATEGORY_FIELDS[category].items():
            self.add_section(body, section_name)
            for label in section_fields:
                self.add_field(body, label)

        self.add_section(body, "۳. منابع تأمین آب و مصارف")
        for label in WATER_FIELDS:
            self.add_field(body, label,
                           "choice" if label == "وضعیت کنتور هوشمند" else "text")

        self.add_section(body, "۴. فاضلاب و تصفیه‌خانه")
        for label in WASTEWATER_FIELDS:
            self.add_field(body, label,
                           "choice" if label == "تصفیه‌خانه دارد؟" else "text")

        self.add_section(body, "۵. پسماند")
        for label in WASTE_FIELDS:
            self.add_field(body, label)

        self.add_section(body, "۶. نتایج آزمایش‌ها (در صورت وجود)")
        self.add_field(body, "تعداد نمونه/آزمایش", default="۱")
        for label in LAB_FIELDS:
            self.add_field(body, label)

        self.add_section(body, "۷. توضیحات و اقدامات کارشناس")
        self.add_field(body, "اقدامات انجام‌شده و سایر توضیحات")
        self.add_field(body, "نام و شماره تماس فرد راهنما")

        self.add_section(body, "۸. تصاویر مستندات بازدید")
        for photo_key in ("عکس اول", "عکس دوم"):
            row = BoxLayout(size_hint_y=None, height=44, spacing=6)
            btn = Button(text=f"انتخاب {photo_key}", size_hint_x=0.4)
            btn.bind(on_release=lambda *a, k=photo_key: self.select_photo(k))
            status = Label(text="انتخاب نشده", size_hint_x=0.6)
            self.photo_status[photo_key] = status
            row.add_widget(btn)
            row.add_widget(status)
            body.add_widget(row)

        self.add_section(body, "۹. ثبت موقعیت‌های مکانی با GPS")
        for location_name in LOCATION_KEYS:
            row = BoxLayout(size_hint_y=None, height=44, spacing=6)
            btn = Button(text=f"ثبت {location_name}", size_hint_x=0.6)
            status = Label(text="ثبت نشده", size_hint_x=0.4)
            btn.bind(on_release=lambda *a, n=location_name, s=status:
                     self.capture_gps(n, s))
            row.add_widget(btn)
            row.add_widget(status)
            body.add_widget(row)

        scroll.add_widget(body)
        self.add_widget(scroll)

        save_btn = Button(text="ذخیره بازدید", size_hint_y=None, height=52,
                          background_color=(0.1, 0.4, 0.7, 1))
        save_btn.bind(on_release=lambda *a: self.collect_and_save())
        self.add_widget(save_btn)

    def add_section(self, layout, title):
        lbl = Label(text=title, font_size="13sp", bold=True,
                    color=(0.1, 0.4, 0.7, 1), size_hint_y=None, height=34,
                    halign="right", valign="middle")
        lbl.bind(size=lbl.setter("text_size", lambda *a: (lbl.width, None)))
        layout.add_widget(lbl)

    def add_field(self, layout, label, kind="text", default=""):
        lbl = Label(text=label, size_hint_y=None, height=28,
                    halign="right", valign="middle")
        lbl.bind(size=lbl.setter("text_size", lambda *a: (lbl.width, None)))
        layout.add_widget(lbl)

        if kind == "choice":
            widget = Spinner(text="انتخاب کنید",
                             values=["انتخاب کنید"] + CHOICES,
                             size_hint_y=None, height=40)
        else:
            widget = TextInput(text=str(default), multiline=False,
                               size_hint_y=None, height=40,
                               halign="right")
        count = self._field_key_counts.get(label, 0) + 1
        self._field_key_counts[label] = count
        storage_key = label if count == 1 else f"{label} ({count})"
        self.fields.append((storage_key, widget, kind))
        layout.add_widget(widget)

    def select_photo(self, photo_key):
        """Open the platform file picker and copy the chosen image privately."""
        def save_selection(selection):
            if not selection:
                return
            source = selection[0]
            try:
                import shutil
                app = App.get_running_app()
                photos_dir = os.path.join(app.user_data_dir, "photos")
                os.makedirs(photos_dir, exist_ok=True)
                source_text = str(source)
                ext = os.path.splitext(source_text.split("?")[0])[1].lower() or ".jpg"
                suffix = "1" if photo_key == "عکس اول" else "2"
                filename = f"visit_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}_{suffix}{ext}"
                destination = os.path.join(photos_dir, filename)
                if source_text.startswith("content://"):
                    # Android's system picker may return a content URI. Read it
                    # through ContentResolver and persist a private app copy.
                    from jnius import autoclass
                    Uri = autoclass("android.net.Uri")
                    PythonActivity = autoclass("org.kivy.android.PythonActivity")
                    stream = PythonActivity.mActivity.getContentResolver().openInputStream(
                        Uri.parse(source_text))
                    if stream is None:
                        raise ValueError("امکان خواندن تصویر انتخاب‌شده وجود ندارد.")
                    try:
                        with open(destination, "wb") as output:
                            while True:
                                byte_value = stream.read()
                                if byte_value == -1:
                                    break
                                output.write(bytes((byte_value,)))
                    finally:
                        stream.close()
                elif os.path.isfile(source_text):
                    shutil.copy2(source_text, destination)
                else:
                    raise ValueError("فایل تصویر انتخاب‌شده قابل خواندن نیست.")
                self.photo_paths[photo_key] = destination
                self.photo_status[photo_key].text = "عکس ذخیره شد"
            except Exception as exc:
                self.photo_status[photo_key].text = "خطا در ذخیره عکس"
                self.show_message("خطای انتخاب تصویر", str(exc))

        try:
            from plyer import filechooser
            self.photo_status[photo_key].text = "در حال باز کردن انتخاب‌گر..."
            filechooser.open_file(on_selection=save_selection,
                                  filters=["*.png", "*.jpg", "*.jpeg", "*.webp"])
        except Exception:
            # Desktop fallback when the platform file chooser is unavailable.
            content = BoxLayout(orientation="vertical", spacing=6, padding=6)
            chooser = FileChooserListView(filters=["*.png", "*.jpg", "*.jpeg", "*.webp"])
            content.add_widget(chooser)
            actions = BoxLayout(size_hint_y=None, height=48, spacing=6)
            ok, cancel = Button(text="انتخاب"), Button(text="لغو")
            actions.add_widget(ok)
            actions.add_widget(cancel)
            content.add_widget(actions)
            popup = Popup(title=f"انتخاب {photo_key}", content=content,
                          size_hint=(0.96, 0.96))
            ok.bind(on_release=lambda *_: (save_selection(chooser.selection), popup.dismiss()))
            cancel.bind(on_release=lambda *_: popup.dismiss())
            popup.open()

    def show_message(self, title, message):
        Popup(title=title, content=Label(text=str(message)),
              size_hint=(0.9, 0.4)).open()

    def capture_gps(self, name, status_label):
        try:
            if hasattr(__import__('sys'), 'getandroidapilevel'):
                from android.permissions import Permission, check_permission, request_permissions
                needed = [Permission.ACCESS_FINE_LOCATION, Permission.ACCESS_COARSE_LOCATION]
                missing = [perm for perm in needed if not check_permission(perm)]
                if missing:
                    status_label.text = "در انتظار مجوز مکان..."
                    def permission_result(permissions, grants):
                        if not all(grants):
                            status_label.text = "مجوز GPS داده نشد"
                            return
                        self._start_gps(name, status_label)
                    request_permissions(missing, permission_result)
                    return
            self._start_gps(name, status_label)
        except Exception as exc:
            status_label.text = "GPS در دسترس نیست"
            self.show_message("خطای GPS", str(exc))

    def _start_gps(self, name, status_label):
        from plyer import gps
        status_label.text = "در حال دریافت GPS..."
        def on_location(**kwargs):
            lat, lon = kwargs.get("lat"), kwargs.get("lon")
            if lat is None or lon is None:
                status_label.text = "موقعیت دریافت نشد"
                return
            self.locations[name] = {
                "latitude": float(lat), "longitude": float(lon),
                "altitude": kwargs.get("altitude"),
                "accuracy_m": kwargs.get("accuracy")}
            status_label.text = "ثبت شد"
            try:
                gps.stop()
            except Exception:
                pass
        gps.configure(on_location=on_location)
        gps.start(minTime=1000, minDistance=1)

    def collect_and_save(self):
        data = {}
        for key, widget, kind in self.fields:
            value = widget.text.strip()
            if kind == "choice" and value == "انتخاب کنید":
                value = ""
            data[key] = value
        data["مسیر عکس اول"] = self.photo_paths["عکس اول"]
        data["مسیر عکس دوم"] = self.photo_paths["عکس دوم"]
        self.on_save(self.category, data, self.locations)


class MainScreen(BoxLayout):
    def __init__(self, app, **kwargs):
        super().__init__(orientation="vertical", spacing=8, padding=12, **kwargs)
        self.app = app
        title = Label(text="سامانه ثبت اطلاعات بازدید میدانی",
                      font_size="18sp", bold=True, size_hint_y=None, height=60,
                      halign="center", valign="middle")
        title.bind(size=title.setter("text_size", lambda *a: (title.width, None)))
        self.add_widget(title)

        for cat in CATEGORY_FIELDS:
            btn = Button(text=cat, size_hint_y=None, height=52)
            btn.bind(on_release=lambda *a, c=cat: self.app.show_form(c))
            self.add_widget(btn)

        records = Button(text="سوابق بازدیدها", size_hint_y=None, height=48)
        records.bind(on_release=lambda *a: self.app.show_records())
        self.add_widget(records)

        self.add_widget(Label())  # spacer


class FieldVisitApp(App):
    def build(self):
        global DB_PATH
        DB_PATH = database_path(self.user_data_dir)
        init_db()
        self.root_layout = BoxLayout(orientation="vertical")
        self.show_home()
        return self.root_layout

    def clear(self):
        self.root_layout.clear_widgets()

    def show_home(self):
        self.clear()
        self.root_layout.add_widget(MainScreen(self))

    def show_form(self, category):
        self.clear()
        form = VisitForm(category, self.save_visit, self.show_home)
        self.root_layout.add_widget(form)

    def save_visit(self, category, data, locations):
        date = data.get("تاریخ بازدید (شمسی)", "") or to_jalali()
        with sqlite3.connect(DB_PATH) as con:
            con.execute(
                "INSERT INTO visits (category, visit_date, created_at, "
                "data_json, locations_json) VALUES (?, ?, ?, ?, ?)",
                (category, date, datetime.now().isoformat(timespec="seconds"),
                 json.dumps(data, ensure_ascii=False),
                 json.dumps(locations, ensure_ascii=False))
            )
        popup = Popup(title="ذخیره شد",
                      content=Label(text="اطلاعات بازدید ذخیره شد."),
                      size_hint=(0.8, 0.3))
        popup.open()
        self.show_home()

    def show_records(self):
        self.clear()
        box = BoxLayout(orientation="vertical", spacing=6, padding=8)
        top = BoxLayout(size_hint_y=None, height=44)
        back = Button(text="بازگشت", size_hint_x=0.3)
        back.bind(on_release=lambda *a: self.show_home())
        top.add_widget(back)
        top.add_widget(Label(text="سوابق بازدیدها"))
        box.add_widget(top)
        scroll = ScrollView()
        list_box = BoxLayout(orientation="vertical", spacing=4,
                             size_hint_y=None, padding=4)
        list_box.bind(minimum_height=list_box.setter("height"))
        with sqlite3.connect(DB_PATH) as con:
            rows = con.execute(
                "SELECT id, category, visit_date, data_json FROM visits "
                "ORDER BY id DESC"
            ).fetchall()
        for vid, cat, date, raw in rows:
            try:
                data = json.loads(raw)
                name = data.get("نام واحد") or "بدون نام"
            except Exception:
                name = "بدون نام"
            row = BoxLayout(size_hint_y=None, height=54, spacing=4)
            lbl = Label(text=f"#{vid} | {cat} | {date} | {name}",
                        halign="right", valign="middle")
            lbl.bind(size=lbl.setter("text_size", lambda *a, w=lbl: (w.width, None)))
            delete_btn = Button(text="حذف", size_hint_x=None, width=68,
                                background_color=(0.75, 0.18, 0.18, 1))
            delete_btn.bind(on_release=lambda *_args, record_id=vid:
                            self.confirm_delete_visit(record_id))
            row.add_widget(lbl)
            row.add_widget(delete_btn)
            list_box.add_widget(row)
        scroll.add_widget(list_box)
        box.add_widget(scroll)
        self.root_layout.add_widget(box)

    def confirm_delete_visit(self, visit_id):
        content = BoxLayout(orientation="vertical", spacing=10, padding=10)
        content.add_widget(Label(text=f"آیا از حذف بازدید شماره {visit_id} مطمئن هستید؟"))
        actions = BoxLayout(size_hint_y=None, height=48, spacing=8)
        yes = Button(text="حذف", background_color=(0.75, 0.18, 0.18, 1))
        no = Button(text="انصراف")
        actions.add_widget(yes)
        actions.add_widget(no)
        content.add_widget(actions)
        popup = Popup(title="تأیید حذف", content=content, size_hint=(0.85, 0.32))
        yes.bind(on_release=lambda *_: (self.delete_visit(visit_id), popup.dismiss()))
        no.bind(on_release=lambda *_: popup.dismiss())
        popup.open()

    def delete_visit(self, visit_id):
        try:
            with sqlite3.connect(DB_PATH) as con:
                con.execute("DELETE FROM visits WHERE id = ?", (visit_id,))
            self.show_records()
        except Exception as exc:
            Popup(title="خطا در حذف", content=Label(text=str(exc)),
                  size_hint=(0.9, 0.35)).open()



if __name__ == "__main__":
    try:
        FieldVisitApp().run()
    except Exception:
        import traceback
        try:
            log_dir = os.path.join(os.path.expanduser("~"), ".fieldvisitapp")
            os.makedirs(log_dir, exist_ok=True)
            with open(os.path.join(log_dir, "startup_error.log"), "a", encoding="utf-8") as log:
                log.write("\n--- "+datetime.now().isoformat()+" ---\n")
                log.write(traceback.format_exc())
        except Exception:
            pass
        raise
