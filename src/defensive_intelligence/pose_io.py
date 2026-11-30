"""Bounded compressed readers. No extraction, complete reads validate CRC."""
from contextlib import contextmanager
import gzip
import struct
import zipfile


@contextmanager
def pose_stream(path, *, member=None, max_uncompressed_bytes=8*1024**3):
    if member is None:
        with gzip.open(path,'rb') as stream:
            yield stream,None
    else:
        # Bound central-directory metadata before ZipFile materializes its entries.
        with path.open('rb') as source:
            source.seek(0,2);size=source.tell();source.seek(max(0,size-65557));tail=source.read(65557)
        end=tail.rfind(b'PK\x05\x06')
        if end<0 or len(tail)-end<22:raise ValueError('ZIP end directory missing')
        directory=struct.unpack_from('<4s4H2LH',tail,end)
        if directory[4]>2 or directory[5]>1024**2:raise ValueError('ZIP directory resource limit exceeded')
        with zipfile.ZipFile(path) as archive:
            members=archive.infolist()
            expected=[x for x in members if x.filename==member]
            ancillary=[x for x in members if x.filename==f'__MACOSX/._{member}']
            if len(expected)!=1 or len(ancillary)>1 or len(members)!=len(expected)+len(ancillary):
                raise ValueError('Unexpected or ambiguous ZIP members')
            info=expected[0]
            for entry in members:
                if entry.is_dir() or entry.flag_bits & 1 or entry.compress_type not in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED):
                    raise ValueError('Unsupported encrypted/compressed ZIP member')
            ancillary_info=[]
            for entry in ancillary:
                if entry.file_size>65536:raise ValueError('ZIP ancillary metadata limit exceeded')
                with archive.open(entry) as extra:
                    if len(extra.read(65537))!=entry.file_size:raise ValueError('ZIP ancillary member length mismatch')
                ancillary_info.append({'member':entry.filename,'bytes':entry.file_size,'crc_status':'PASS'})
            if info.file_size>max_uncompressed_bytes:
                raise ValueError('ZIP uncompressed size limit exceeded')
            with archive.open(info) as stream:
                yield stream,{'member':member,'uncompressed_bytes':info.file_size,'crc32':f'{info.CRC:08x}','ancillary_metadata':ancillary_info}


def validate_zip(path,member,max_uncompressed_bytes,progress=None,cancel=None):
    total=0
    with pose_stream(path,member=member,max_uncompressed_bytes=max_uncompressed_bytes) as (stream,info):
        while block:=stream.read(1024**2):
            if cancel and cancel():raise InterruptedError('ZIP validation cancelled')
            total+=len(block)
            if total>max_uncompressed_bytes:raise ValueError('Uncompressed byte limit exceeded')
            if progress:progress(total,info['uncompressed_bytes'])
        if total!=info['uncompressed_bytes']:raise ValueError('ZIP member length mismatch')
    return dict(info,read_bytes=total,crc_status='PASS')
