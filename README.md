# Polymarket ╢╠╞┌╝╙├▄╗ї▒╥╘д▓т╫╘╢п╜╗╥╫╧╡═│

Polymarket ╔╧ BTC/SOL ╡╚╢╠╞┌ги5m/15mгй╝╙├▄╗ї▒╥╘д▓т╩╨│б╡─╫╘╢п╗п╜╗╥╫╗·╞ў╚╦бг

## ╧╡═│╝▄╣╣

`
й░йдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдй┤
йж         Web UI (FastAPI)           йж
йж      http://localhost:8080         йж
й╕йдйдйдйдйдйдйдйдйдй╨йдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдй╝
          йж HTTP/WS
й░йдйдйдйдйдйдйдйдйдиЛйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдй┤
йж          Strategy Engine           йж
йж  й░йдйдйдйдйдйдйдйдйдйдй┤  й░йдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдй┤  йж
йж  йжPrice Gap йж  йжOrderbook       йж  йж
йж  йжStrategy  йж  йжImbalance       йж  йж
йж  й╕йдйдйдйдйдйдйдйдйдйдй╝  й╕йдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдй╝  йж
й╕йдйдйдйдйдйдйдйдйдй╨йдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдй╝
          йж
й░йдйдйдйдйдйдйдйдйдиЛйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдй┤
йж      Execution Layer (CLOB)       йж
йж  Order Manager + Risk Manager     йж
й╕йдйдйдйдйдйдйдйдйдй╨йдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдй╝
          йж
й░йдйдйдйдйдйдйдйдйдиЛйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдй┤
йж      Data Layer                    йж
йж  Gamma API + WebSocket + Price    йж
й╕йдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдйдй╝
`

## ┐ь╦┘┐к╩╝

### 1. ░▓╫░╥└└╡

`ash
cd polymarket-auto
pip install -r requirements.txt
`

### 2. ┼ф╓├

`ash
cp .env.example .env
# ▒р╝н .env ╠ю╚ы─у╡─┼ф╓├
`

### 3. ╔и├ш┐╔╙├╩╨│б

`ash
python main.py scan btc-5m
`

### 4. ╞Ї╢п╜╗╥╫╧╡═│

`ash
# ─г─т─г╩╜ги─м╚╧гй+ Web UI
python main.py run

# ╜Ў─г─т╜╗╥╫ги╬▐ Web UIгй
python main.py run --no-web

# ╩╡┼╠─г╩╜
python main.py run --mode live
`

┤Є┐к http://localhost:8080 ▓щ┐┤╝р┐╪├ц░хбг

## ▓▀┬╘╦╡├ў

### Price Gap Strategyги╝█╕ё╞л▓ю▓▀┬╘гй
- ╝ь▓т╩╨│б╢╘ Yes token ╡─╢и╝█╙ы BTC ▓╬┐╝╝█╕ё╓о╝ф╡─╞л▓ю
- ╡▒╩╨│б╢и╝█╞л└ы 0.5 ╗∙╫╝╧▀│м╣¤у╨╓╡╩▒▓·╔·╜╗╥╫╨┼║┼
- ╩╩║╧╫ў╬к╛∙╓╡╗╪╕┤▓▀┬╘

### Orderbook Imbalance Strategyги╢й╡е▓╛╩з║т▓▀┬╘гй
- ╖╓╬Ў┬Є┬Ї┼╠╔ю╢╚╖╓▓╝
- ╡▒─│╥╗╖╜╧Є╔ю╢╚╧╘╓°╒╝╙┼╩▒гм└√╙├╢╠╞┌╤╣┴ж╖╜╧Є╜╗╥╫

## ┼ф╓├▓╬╩¤

| ▓╬╩¤ | ╦╡├ў | ─м╚╧╓╡ |
|------|------|--------|
| TRADING_MODE | simulation/live | simulation |
| ENTRY_THRESHOLD | ╨┼║┼╫ю╡═╨┼╨─у╨╓╡ | 0.75 |
| MIN_GAP_PERCENT | ╫ю╨б╝█╕ё╞л▓ю░┘╖╓▒╚ | 10 |
| MAX_POSITION_SIZE_USDC | ╡е▒╩╫ю┤є╜Ё╢ю | 100 |
| RISK_PER_TRADE_PERCENT | ╡е▒╩╖ч╧╒▒╚└¤ | 2.0% |
| MAX_CONCURRENT_TRADES | ╫ю┤є▓в╖в╜╗╥╫╩¤ | 3 |

## ╧ю─┐╜с╣╣

`
polymarket-auto/
  config/         ┼ф╓├╣▄└э
  models/         ╩¤╛▌─г╨═
  collector/      ╩¤╛▌▓╔╝п▓у (Gamma API, WebSocket, Price)
  strategy/       ▓▀┬╘╥¤╟ц (Price Gap, Orderbook)
  trader/         ╜╗╥╫╓┤╨╨▓у (CLOB, Order Manager, Risk Manager)
  webui/          Web ╝р┐╪├ц░х (FastAPI)
  main.py         ╓ў╚ы┐┌
  data/           ╩¤╛▌┤ц┤в
  logs/           ╘╦╨╨╚╒╓╛
`

## ╖ч╧╒╠с╩╛

?? **▒╛╚э╝■╜Ў╣й╜╠╙¤║═╤╨╛┐╙├═╛бг╜╗╥╫╝╙├▄╗ї▒╥╘д▓т╩╨│б╔ц╝░╓╪┤є▓╞╬ё╖ч╧╒бг**
- ╗╪▓т▒э╧╓▓╗┤·▒э╬┤└┤╜с╣√
- ╙└╘╢▓╗╥к═╢╚ы─у╬▐╖и│╨╩▄╦Ё╩з╡─╜Ё╢ю
- ╜и╥щ╧╚╘┌─г─т─г╩╜╧┬│ф╖╓▓т╩╘


## Docker щГич╜▓

### цЮДх╗║хТМхРпхКи

```bash
# цЮДх╗║щХЬхГП
docker-compose build

# хРпхКицЬНхКб (цибцЛЯцибх╝П + Web UI)
docker-compose up -d

# цЯечЬЛцЧех┐Ч
docker-compose logs -f
```

хРпхКихРО Web щЭвцЭ┐ф╜Нф║О http://localhost:8080

### чОпхвГхПШщЗПщЕНч╜о

хдНхИ╢ `.env.example` ф╕║ `.env`я╝Мх╣╢щЕНч╜оф╗еф╕ЛхПВцХ░я╝Ъ

```bash
# ч╜Сч╗Ьф╗гчРЖя╝Иф╕нхЫ╜хдзщЩЖчФицИ╖х┐ЕщЬАя╝Й
HTTP_PROXY=http://your-proxy:port
HTTPS_PROXY=http://your-proxy:port

# Polymarket API хЗншпБя╝ИхоЮчЫШх┐ЕщЬАя╝Й
POLY_PRIVATE_KEY=your_private_key
POLYMARKET_API_KEY=your_api_key
POLYMARKET_SECRET=your_api_secret
POLY_FUNDER_ADDRESS=0x...
```

### ш┐РшбМцибх╝П

```bash
# цибцЛЯцибх╝Пя╝Ищ╗Шшодя╝Мф╕Нф╜┐чФи .env ф╕нчЪДчзБщТея╝Й
docker-compose up -d

# хоЮцЧ╢чЫСцОзщЭвцЭ┐я╝Иф╗Е Web UIя╝МцЧаф║дцШУх╛кчОпя╝Й
docker-compose run --service-ports polymarket-bot python start.py
```

### цМБф╣ЕхМЦцХ░цНо

хо╣хЩих░Жф╗еф╕ЛчЫох╜ХцМВш╜╜хИ░хо┐ф╕╗цЬ║я╝Ъ

- `./data/` тАФ BTC ф╗╖ца╝хОЖхП▓цХ░цНо
- `./logs/` тАФ ш┐РшбМцЧех┐Ч

### шЗкхоЪф╣ЙхС╜ф╗д

```bash
# цЙлцППх╕ВхЬ║
docker-compose run --rm polymarket-bot python main.py scan btc-5m

# цЯечЬЛч│╗ч╗Яф┐бцБп
docker-compose run --rm polymarket-bot python main.py info
```

## х╕╕шзБщЧощвШ

### Web UI цЧац│ХхРпхКи

чбоф┐Э 8080 члпхПгцЬкшвлхНачФия╝МцИЦщАЪш┐З `-p` хПВцХ░цМЗхоЪхЕ╢ф╗ЦчлпхПгя╝Ъ

```bash
# ф┐оцФ╣ docker-compose.yml ф╕н ports цШах░Д
ports:
  - "8081:8080"
```

### API ш┐ЮцОеш╢ЕцЧ╢

ф╕нхЫ╜хдзщЩЖчФицИ╖щЬАшжБщАЪш┐Зф╗гчРЖшо┐щЧохдЦщГи APIя╝Мшп╖хЬи `.env` ф╕нщЕНч╜оя╝Ъ

```bash
HTTP_PROXY=http://127.0.0.1:7897
HTTPS_PROXY=http://127.0.0.1:7897
```

### цЧац│Хшп╗хПЦ BTC 5m х╕ВхЬ║

Polymarket чЪД BTC 5хИЖщТЯщвДц╡Лх╕ВхЬ║ф╜┐чФиф╕НхРМчЪД API хнЧцо╡хРНуАВч│╗ч╗Ях╖▓шЗкхКищАВщЕНуАВ
