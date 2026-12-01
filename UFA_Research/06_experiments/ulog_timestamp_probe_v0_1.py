"""Narrow ULog-prefix reader: definitions and vehicle_status timestamps only."""
from collections import Counter
import struct

MAGIC=b'ULog\x01\x12\x35'


def parse_prefix(raw):
    if len(raw)<16 or raw[:7]!=MAGIC or raw[7]!=1:raise ValueError('Unsupported ULog header/version')
    result=dict(format_version=raw[7],header_timestamp_integer=int.from_bytes(raw[8:16],'little'),
        format_definitions={},subscriptions=[],version_metadata={},vehicle_status_timestamps=[],
        complete_frames=0,partial_final_frame=False,limits='Prefix only; not a general ULog parser or full log integrity check.')
    formats={};active={};counts=Counter();offset=16;flags_checked=False
    while offset+3<=len(raw):
        size,kind=struct.unpack_from('<HB',raw,offset);end=offset+3+size
        if end>len(raw):result['partial_final_frame']=True;break
        payload=raw[offset+3:end];name=chr(kind)
        if not flags_checked and name!='B':raise ValueError('Missing initial flag-bits frame')
        if name=='B':
            if len(payload)<16:raise ValueError('Short flags frame')
            incompatible=payload[8:16]
            if incompatible[0]&~1 or any(incompatible[1:]):raise ValueError('Unknown incompatibility flags')
            appended=[]
            if incompatible[0]&1:
                if len(payload)<40:raise ValueError('Short appended-data flag frame')
                appended=list(struct.unpack_from('<QQQ',payload,16))
                if any(0<x<len(raw) for x in appended):raise ValueError('Prefix enters appended section; unsupported')
            result['incompatibility_flags_hex']=incompatible.hex();result['appended_offsets']=appended;flags_checked=True
        elif name=='F':
            text=payload.decode('utf-8');topic,definition=text.split(':',1)
            if topic in formats and formats[topic]!=definition:raise ValueError('Changing format definition unsupported')
            formats[topic]=definition
            if topic=='vehicle_status':result['format_definitions'][topic]=definition
        elif name=='A':
            if len(payload)<4:raise ValueError('Short subscription')
            multi=payload[0];msgid=int.from_bytes(payload[1:3],'little');topic=payload[3:].decode('utf-8')
            if msgid in active and active[msgid]!=(topic,multi):raise ValueError('Conflicting subscription ID')
            active[msgid]=(topic,multi)
            if topic=='vehicle_status':result['subscriptions'].append(dict(frame_offset=offset,msg_id=msgid,multi_id=multi,topic=topic))
        elif name=='R':
            if len(payload)!=2:raise ValueError('Unexpected removal frame')
            active.pop(int.from_bytes(payload,'little'),None)
        elif name=='I' and payload:
            length=payload[0]
            if 1+length>len(payload):raise ValueError('Malformed info key')
            key=payload[1:1+length].decode('utf-8');parts=key.rsplit(' ',1)
            if len(parts)==2 and parts[1] in {'ver_sw','ver_hw','ver_sw_release','ver_sw_branch'}:
                value=payload[1+length:]
                result['version_metadata'][parts[1]]=dict(type=parts[0],value=value.rstrip(b'\x00').decode('utf-8') if parts[0].startswith('char[') else value.hex())
        elif name=='D':
            if len(payload)<2:raise ValueError('Short data frame')
            msgid=int.from_bytes(payload[:2],'little');subscription=active.get(msgid)
            if subscription==('vehicle_status',0):
                definition=formats.get('vehicle_status')
                if definition is None or definition.split(';',1)[0].strip()!='uint64_t timestamp':raise ValueError('Timestamp is not verified first uint64 field')
                if len(payload)<10:raise ValueError('Short vehicle timestamp')
                timestamp=int.from_bytes(payload[2:10],'little')
                result['vehicle_status_timestamps'].append(dict(frame_offset=offset,timestamp_integer=timestamp,msg_id=msgid))
        counts[name]+=1;result['complete_frames']+=1;offset=end
    if offset<len(raw):result['partial_final_frame']=True
    result['parsed_prefix_bytes']=offset;result['frame_type_counts']=dict(counts)
    return result
