"""Read-only room projection. Never send free text which can contain secret roles."""
def view(room):
    return {'room_id':room['room_id'],'status':room['status'],'mode':room.get('mode','random'), 'players':[{'name':p['name'],'guessed':bool(p.get('guessed'))} for p in room.get('players',{}).values()], 'chat':[{'text': {'question':'Savol berildi','guess':'Taxmin bildirildi','chat':'Xabar yuborildi','system':'O‘yin yangilandi'}.get(m.get('kind'),'O‘yin yangilandi'), 'ts':m.get('ts',0)} for m in room.get('chat',[])[-50:]]}
