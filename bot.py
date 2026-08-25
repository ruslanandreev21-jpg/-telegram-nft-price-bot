import asyncio, os, re, aiohttp
from aiogram import Bot, Dispatcher, F
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.types import Message

TOKEN=os.getenv("BOT_TOKEN")
API="https://giftasset.gifts/api/v1/gifts/get_gift_by_name"
dp=Dispatcher()
URL_RE=re.compile(r"https?://t\\.me/nft/([A-Za-z0-9_-]+)",re.I)

def fmt(x):
    if x is None: return "—"
    try: return f"{float(x):,.2f}".replace(","," ")
    except: return str(x)

async def lookup(name):
    async with aiohttp.ClientSession(headers={"User-Agent":"Mozilla/5.0"}) as s:
        async with s.get(API,params={"name":name},timeout=20) as r:
            return await r.json() if r.status==200 else None

@dp.message(F.text)
async def message(m: Message):
    hit=URL_RE.search(m.text)
    if not hit:
        await m.answer("👋 Пришли ссылку на подарок, например:\nhttps://t.me/nft/FaithAmulet-20954")
        return
    name=hit.group(1)
    await m.answer("🔎 Проверяю подарок и рыночные цены…")
    d=await lookup(name)
    if not d:
        await m.answer("⚠️ Не удалось получить данные сейчас. Попробуй ещё раз через несколько секунд.")
        return
    a=d.get("attributes",{}); market=d.get("market_floor",{}); p=d.get("providers",{})
    def attr(k):
        x=a.get(k,{})
        r=x.get("readable_rarity")
        return f"{x.get('name','—')} ({r}%)" if r else x.get("name","—")
    title=d.get("telegram_gift_title") or name
    number=d.get("telegram_gift_number") or d.get("collectible_id") or "—"
    out=[f"🎁 <b>{title} #{number}</b>","","📋 <b>Информация:</b>",
         f"• Model: {attr('MODEL')}",f"• Backdrop: {attr('BACKDROP')}",f"• Symbol: {attr('SYMBOL')}" ,
         "","💰 <b>РЫНОЧНАЯ ЦЕНА:</b>",
         f"• Floor: <b>{fmt(market.get('min'))} TON</b>",
         f"• Average: <b>{fmt(market.get('avg'))} TON</b>",
         f"• Max: <b>{fmt(market.get('max'))} TON</b>"]
    for k,label in (("getgems","GetGems"),("tonnel","Tonnel"),("portals","Portals")):
        if p.get(k,{}).get("collection_floor") is not None:
            out.append(f"• {label}: <b>{fmt(p[k]['collection_floor'])} TON</b>")
    if d.get("total_amount"): out += ["",f"📦 Выпущено: {d['total_amount']:,}".replace(","," ")]
    out += ["",f"🔗 https://t.me/nft/{name}"]
    await m.answer("\n".join(out),disable_web_page_preview=False)

async def main():
    if not TOKEN: raise RuntimeError("BOT_TOKEN is not set")
    bot=Bot(TOKEN,default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    await dp.start_polling(bot)

if __name__=="__main__": asyncio.run(main())
