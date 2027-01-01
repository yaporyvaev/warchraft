from pathlib import Path
import ctypes as c,sys,shutil
root=Path(__file__).resolve().parents[1]
src=root/'77159_blyat.w3x'
dll=c.WinDLL(str(root/'tools/storm/x64/StormLib.dll'),use_last_error=True)
for api in ('SFileOpenArchive','SFileCloseArchive','SFileCreateArchive','SFileCompactArchive',
            'SFileAddFileEx','SFileRemoveFile','SFileOpenFileEx','SFileReadFile','SFileCloseFile'):
    getattr(dll,api).restype=c.c_bool
h=c.c_void_p()
def check(ok):
    if not ok: raise c.WinError(c.get_last_error())
def archive(path,write=False):
    check(dll.SFileOpenArchive(str(path),0,0 if write else 0x100,c.byref(h)))
def read(name):
    f=c.c_void_p()
    if not dll.SFileOpenFileEx(h,name.encode(),0,c.byref(f)): return None
    size=dll.SFileGetFileSize(f,None)
    if size<0: dll.SFileCloseFile(f); return None
    data=c.create_string_buffer(size)
    check(dll.SFileReadFile(f,data,size,None,None))
    dll.SFileCloseFile(f)
    return data.raw
def close():
    check(dll.SFileCloseArchive(h))
if __name__=='__main__':
    archive(src)
    names=['(listfile)','scripts\\war3map.j','war3mapUnits.doo','war3mapMap.blp','war3mapPreview.tga','war3mapMisc.txt','war3mapSkin.txt']+['war3map.'+x for x in 'j lua wtg wct w3i wts w3e doo wpm shd w3r w3c w3s w3u w3t w3b w3d w3a w3h w3q imp'.split()]
    for n in names:
        b=read(n)
        if b is not None:
            p=root/'source'/n
            p.parent.mkdir(parents=True,exist_ok=True)
            if not p.exists(): p.write_bytes(b)
            print(n,len(b),b[:24])
    close()

