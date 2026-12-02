# SmartMarket (POS & Shop Management System)

Do'konlar, mahsulotlar, savdo (chek) va foydalanuvchi rollarini boshqarish uchun Django asosidagi tizim.

## Modullar
* `custom_auth` — foydalanuvchilar, rollar va do'kon profillari (`ShopProfile`)
* `products` — kategoriyalar va mahsulotlar (`Category`, `Product`)
* `sales` — savdolar va chek mahsulotlari (`Sale`, `SaleItem`)
* `dashboard` — boshqaruv paneli

## Docker orqali ishga tushirish
1. `.env.example` asosida `.env` fayl yarating va qiymatlarni to'ldiring:
   ```bash
   cp .env.example .env