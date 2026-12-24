"""Read-only room projection. Never send free text which can contain secret roles."""
def view(room):
    return {'room_id':room['room_id'],'status':room['status'],'mode':room.get('mode','random'), 'players':[{'name':p['name'],'guessed':bool(p.get('guessed'))} for p in room.get('players',{}).values()], 'chat':[{'text': {'question':'Savol berildi','guess':'Taxmin bildirildi','chat':'Xabar yuborildi','system':'O‘yin yangilandi'}.get(m.get('kind'),'O‘yin yangilandi'), 'ts':m.get('ts',0)} for m in room.get('chat',[])[-50:]]}

def live(room, remaining):
    data = view(room)
    phase = room.get("phase")
    data["stage"] = {"waiting_question":"Savol kutilmoqda","voting_question":"Savolga ovoz berish",
                     "voting_guess":"Taxmin tekshirilmoqda"}.get(phase,"Yakunlandi")
    data["seconds"] = remaining
    order = room.get("order",[])
    current = order[room.get("turn_idx",0)%len(order)] if order else None
    for p,(uid,source) in zip(data["players"],room["players"].items()):
        p.update(out=bool(source.get("eliminated")),turn=uid==current and room["status"]=="playing",
                 voted=uid in room.get("votes",{}) and str(phase).startswith("voting"))
    return data
