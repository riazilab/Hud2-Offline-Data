# Hud2 Offline Data

داده‌های آفلاین جاده‌های استان‌های ایران برای اپ **Hud_2**.

## ساختار

- `versions.json` — اپ این فایل را چک می‌کند تا ببیند آپدیت هست یا نه
- `data/` — فایل‌های PBF فیلترشده هر استان (جاده‌ها)
- `.github/workflows/update-provinces.yml` — اجرای خودکار **ماهی یک‌بار**

## منبع داده

[Geofabrik Iran extract](https://download.geofabrik.de/asia/iran.html) (~220 MB) → برش استان → فیلتر `highway=*`

## زمان‌بندی

| رویداد | زمان |
|--------|------|
| خودکار | روز ۱ هر ماه، ساعت 03:00 UTC |
| دستی | Actions → Update Province Extracts → Run workflow |

## استفاده در اپ

```
GET https://raw.githubusercontent.com/riazilab/Hud2-Offline-Data/main/versions.json
```

سپس از فیلد `url` هر استان فایل را دانلود کنید.
