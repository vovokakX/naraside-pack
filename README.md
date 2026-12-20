# NaraSide Craft — сборка сервера, второй сезон

Minecraft **1.20.1** · Forge **47.4.28** · IP: `narasidecraft.play.ski`

## ⬇️ Скачать

- **[NaraSide-Craft.mrpack](https://github.com/vovokakX/naraside-pack/releases/latest/download/NaraSide-Craft.mrpack)** — для Prism Launcher, Modrinth App, ATLauncher
- **[NaraSide-Craft-mods.zip](https://github.com/vovokakX/naraside-pack/releases/latest/download/NaraSide-Craft-mods.zip)** — для TLauncher и обычного лаунчера (Windows)

Моды первого сезона не подходят: ставь сборку заново.

## Установка

**Prism Launcher / Modrinth App:** «Добавить сборку» → «Импорт» → выбери `NaraSide-Craft.mrpack`. Лаунчер сам поставит Forge и скачает моды.

**TLauncher / обычный лаунчер:**
1. Поставь Forge 1.20.1 (в TLauncher — версия «Forge 1.20.1»), запусти игру один раз и закрой.
2. Распакуй `NaraSide-Craft-mods.zip` целиком и запусти `УСТАНОВИТЬ.bat`. Он скачает моды с Modrinth в `%appdata%\.minecraft\mods`, старая папка `mods` будет переименована.
3. Запусти Forge 1.20.1 и заходи на сервер.

Выдели игре 4–6 ГБ памяти. Ресурспаки скачаются сами при первом запуске, поэтому он дольше обычного.

Дальше сборка обновляется сама: мод NaraSide Updater при запуске игры сверяет её с последним релизом. Отключить: создай пустой файл `config/naraside-noupdate`.

При первом входе придумай пароль: `/register <пароль> <пароль>`.

## Состав

См. [CREDITS.md](CREDITS.md). Сторонние моды принадлежат своим авторам и скачиваются с Modrinth.
