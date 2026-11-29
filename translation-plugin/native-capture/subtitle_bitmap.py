"""Render on Mac, send packed monochrome subtitles, not font files."""
from PIL import Image,ImageDraw,ImageFont
import re
import os
import math
import time
from pathlib import Path

WIDTH,HEIGHT,MAX_PAGES=864,144,4
PAGE_BYTES=WIDTH*HEIGHT//8
def default_font():
    if os.name=='nt':
        fonts=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
        for name in ('msjh.ttc','msjhbd.ttc','mingliu.ttc','msyh.ttc','simsun.ttc','seguiemj.ttf'):
            if (fonts/name).is_file():return str(fonts/name)
        return str(fonts/'msjh.ttc')
    return '/System/Library/Fonts/STHeiti Medium.ttc'
FONT=os.environ.get('VITATRANSLATE_FONT',default_font())

def retry_clock(value):
    if type(value) not in (int,float) or not math.isfinite(value):return None
    try:return time.strftime('%H:%M:%S',time.localtime(math.ceil(value)))
    except (ValueError,OverflowError,OSError):return None

def retry_text(value):
    if retry_clock(value) is None:return None
    seconds=max(0,math.ceil(value-time.time()))
    if seconds==0:return '冷卻已結束，可再次嘗試'
    minutes,seconds=divmod(seconds,60)
    return '冷卻剩餘：'+(f'{minutes} 分 {seconds:02d} 秒' if minutes else f'{seconds} 秒')

def region_text(region):
    if region.get('translation'):return region['translation']
    status=region.get('translation_status')
    error=region.get('error','')
    http=region.get('http_status')
    if error in ('all_keys_rate_limit_cooldown','shared_rate_limit_cooldown') or region.get('all_keys_retry_at') is not None:
        clock=retry_clock(region.get('all_keys_retry_at',region.get('retry_at')))
        return '所有 API 暫時受限\n'+(f'最快可於 {clock} 再次翻譯' if clock else '請稍後再試')
    if http==429:
        key=region.get('key_number')
        if type(key) is not int or not 1<=key<=8:return 'API 額度限制，請稍後再試'
        reason={'TPD':'每日 Token 額度不足','TPM':'每分鐘 Token 額度不足','RPD':'每日請求次數不足','RPM':'每分鐘請求次數不足'}.get(region.get('rate_reason'),'暫時受到額度限制')
        wait=retry_text(region.get('retry_at'))
        return '\n'.join([f'API {key} {reason}',*([wait] if wait else []),'下次翻譯將自動選擇可用 API'])
    if http in (401,403):return '［API Key 或模型權限錯誤］'
    if error=='incomplete_response':
        if region.get('output_limited'):
            return 'AI 輸出未完成（長度限制）\n'+('請降低推理等級或縮小翻譯區域' if region.get('lower_effort_available') else '請縮小翻譯區域')
        return 'AI 輸出未完成\n請重新嘗試翻譯'
    if status=='not_configured':return '［尚未設定翻譯 API］'
    if status=='api_error':
        if isinstance(http,int):return f'［API 翻譯失敗 HTTP {http}］'
        if isinstance(error,str) and re.fullmatch(r'[A-Za-z0-9_-]{1,80}',error):return '［翻譯失敗：'+error+'］'
        return '［API 翻譯失敗］'
    if region.get('text'):return '［此區翻譯失敗］'
    return ''

def wrap(text,font,limit):
    for paragraph in text.splitlines():
        line=''
        for ch in paragraph:
            if line and font.getlength(line+ch)>limit:
                yield line
                line=''
            line+=ch
        if line:yield line

def render_pages(analysis):
    font=ImageFont.truetype(FONT,26,index=0)
    small=ImageFont.truetype(FONT,17,index=0)
    regions=analysis.get('regions',[])
    lines=[]
    for region in regions:
        value=region_text(region)
        if value:lines.extend(wrap(value,font,WIDTH-36))
    if not lines:lines=['未辨識到可翻譯文字。']
    # Three readable lines per page, capped at four pages.
    truncated=len(lines)>MAX_PAGES*3
    if truncated:lines=lines[:MAX_PAGES*3-1]+['… 更多內容請查看工作台。']
    groups=[lines[i:i+3] for i in range(0,len(lines),3)]
    pages=[]
    for i,group in enumerate(groups):
        im=Image.new('1',(WIDTH,HEIGHT),0)
        d=ImageDraw.Draw(im)
        d.text((16,5),f'翻譯  {i+1}/{len(groups)}   '+('點面板換頁' if len(groups)>1 else '點右上按鈕關閉'),font=small,fill=1)
        d.line((16,29,WIDTH-16,29),fill=1,width=1)
        for n,line in enumerate(group):d.text((16,34+n*34),line,font=font,fill=1)
        raw=im.tobytes()
        assert len(raw)==PAGE_BYTES
        pages.append(raw)
    return pages

def render_custom(analysis,width,height,size):
    """Reflow the already translated text; no OCR or LLM invocation."""
    if not (256<=width<=896 and width%8==0 and 96<=height<=256 and 16<=size<=36):
        raise ValueError('invalid panel geometry')
    font=ImageFont.truetype(FONT,size,index=0)
    small=ImageFont.truetype(FONT,16,index=0)
    lines=[]
    for r in analysis.get('regions',[]):
        value=region_text(r)
        if value:lines.extend(wrap(value,font,width-28))
    if not lines:lines=['未辨識到文字。']
    step=size+8
    count=max(1,(height-44)//step)
    cap=MAX_PAGES*count
    if len(lines)>cap:lines=lines[:cap-1]+['…（內容過長）']
    groups=[lines[i:i+count] for i in range(0,len(lines),count)]
    pages=[]
    for i,group in enumerate(groups):
        im=Image.new('1',(width,height),0);d=ImageDraw.Draw(im)
        d.text((12,5),f'翻譯 {i+1}/{len(groups)}',font=small,fill=1)
        d.line((12,30,width-12,30),fill=1)
        for n,line in enumerate(group):d.text((12,34+n*step),line,font=font,fill=1)
        pages.append(im.tobytes())
    return pages
