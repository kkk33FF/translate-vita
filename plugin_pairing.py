"""Personalize our own precompiled generic VitaTranslate user plugin.

The build supplies an uncompressed VitaSDK FSELF and its generic VELF. Only
our reserved configuration slot and the SDK's module-ID/digest fields change.
No SDK, platform-native executable, or third-party binary patcher is needed.
"""
import hashlib
import struct
import zlib

SLOT=(b'VTZ0'+b'VITATRANSLATE_PAIRING_SLOT_2026_V1').ljust(391,b'\0')

def unique(data, pattern):
    pos=data.find(pattern)
    if pos<0 or data.find(pattern,pos+1)>=0:raise ValueError('PSV 插件配對模板無效。')
    return pos

def personalize(template, packed_velf, pairing):
    if len(pairing)!=391 or pairing[:4]!=b'VTN1' or pairing[326]!=4:
        raise ValueError('PSV 配對資料格式錯誤。')
    velf=zlib.decompress(packed_velf)
    if velf[:4]!=b'\x7fELF' or template[:4]!=b'SCE\0':raise ValueError('PSV 插件模板格式錯誤。')
    # The SDK computes the module NID from the double SHA-256 of the VELF,
    # then hashes the VELF with that NID installed. Only our generated assets
    # are accepted: exact slot, one NID, matching original digest and segments.
    nid=hashlib.sha256(hashlib.sha256(velf).digest()).digest()[:4][::-1]
    pos=unique(velf,SLOT); fpos=unique(template,SLOT)
    fnid=unique(template,nid)
    phoff=struct.unpack_from('<I',velf,28)[0]
    count=struct.unpack_from('<H',velf,44)[0]
    sec=struct.unpack_from('<Q',template,0x58)[0]
    vnid=None; mapped_slot=None; segments=[]
    for i in range(count):
        _,offset,_,_,size,*_=struct.unpack_from('<8I',velf,phoff+32*i)
        off,length,compression,encryption=struct.unpack_from('<4Q',template,sec+32*i)
        if compression!=1 or encryption!=2 or size>length or off+size>len(template) or offset+size>len(velf):raise ValueError('PSV 插件模板區段無效。')
        segments.append((offset,off,size))
        if off<=fnid<=off+size-4:vnid=offset+fnid-off
        if offset<=pos<=offset+size-len(SLOT):mapped_slot=off+pos-offset
    if vnid is None or mapped_slot!=fpos:raise ValueError('PSV 插件模板定位失敗。')
    original=bytearray(velf);original[vnid:vnid+4]=nid
    if any(original[a:a+n]!=template[b:b+n] for a,b,n in segments):raise ValueError('PSV 插件模板內容不一致。')
    digest=hashlib.sha256(original).digest();dp=unique(template,digest)
    updated=bytearray(velf);updated[pos:pos+391]=pairing
    new_nid=hashlib.sha256(hashlib.sha256(updated).digest()).digest()[:4][::-1]
    updated[vnid:vnid+4]=new_nid
    result=bytearray(template);result[fpos:fpos+391]=pairing;result[fnid:fnid+4]=new_nid;result[dp:dp+32]=hashlib.sha256(updated).digest()
    if len(result)!=len(template):raise ValueError('PSV 插件配對失敗。')
    return bytes(result)
