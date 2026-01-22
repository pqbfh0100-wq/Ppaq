
#========(قسم لوحة الادمن)========#

import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import json
import os

TOKEN = "8341911419:AAE2mFcxw12hipaB2wtpfWL71w8SRCeJ1ww"
ADMIN_ID = 7220235772 

bot = telebot.TeleBot(TOKEN)


DATA_FILE = 'data.json'




def save_data(data):
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"خطأ في حفظ البيانات: {e}")

def load_data():
    default_data = {
        "admins": [ADMIN_ID],
        "channels": [],
        "users": [],
        "force_subscribe_channels": [],
        "bot_status": "on",
        "banned": []
    }

    if not os.path.exists(DATA_FILE):
        save_data(default_data)
        return default_data

    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            if not content:
                save_data(default_data)
                return default_data

            data = json.loads(content)

            
            for key, default_value in default_data.items():
                if key not in data or not isinstance(data[key], type(default_value)):
                    data[key] = default_value

            save_data(data)
            return data

    except Exception as e:
        print(f"⚠️ خطأ في قراءة البيانات: {e}")
        save_data(default_data)
        return default_data


bot_data = load_data()


def is_admin(user_id):
	return user_id in bot_data['admins']
	
def get_admin_menu():
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton("👥 إدارة المستخدمين", callback_data="users"),
        InlineKeyboardButton("📢 إرسال إذاعة", callback_data="admin_broadcast")
    )
    markup.add(
        InlineKeyboardButton("📊 الإحصائيات", callback_data="stats")
    )
    markup.add(
        InlineKeyboardButton("❌ إيقاف البوت", callback_data="bot_off"),
        InlineKeyboardButton("✅ تشغيل البوت", callback_data="bot_on")
    )
    markup.add(
        InlineKeyboardButton("🔗 الاشتراك الإجباري", callback_data="subscribed")
    )
    return markup
    

def get_force_subscribe_keyboard():
    markup = InlineKeyboardMarkup()
    for channel in bot_data.get('force_subscribe_channels', []):
        markup.add(InlineKeyboardButton(
            text=f"📲 اشترك في {channel}",
            url=f"https://t.me/{channel.replace('@', '')}"
        ))
    markup.add(InlineKeyboardButton(
        text="✅ تحقق",
        callback_data="check_subscription"
    ))
    return markup
    
    
def subscribed_menu():
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("➕ إضافة قناة", callback_data="add_channel"),
        InlineKeyboardButton("📋 عرض القنوات", callback_data="list_channels"),
        InlineKeyboardButton('رجوع للبداية', callback_data='back')
    )
    return markup
    
    
def users_menu():
	markup = InlineKeyboardMarkup(row_width=2)
	markup.add(
        InlineKeyboardButton("🔒 حظر عضو", callback_data="ban_user"),
        InlineKeyboardButton("🔓 فك الحظر", callback_data="unban_user")
    )
	
	markup.add(
        InlineKeyboardButton("➕ إضافة أدمن", callback_data="add_admin"),
        InlineKeyboardButton("🗑️ حذف أدمن", callback_data="remove_admin"),
        InlineKeyboardButton('رجوع للبداية', callback_data='back')
    )
    
	return markup

   
   
   
    
    
    
    
@bot.message_handler(commands=['admin'])
def admin_commands(msg):
    name = msg.from_user.first_name
    if not is_admin(msg.from_user.id):
        bot.send_message(msg.chat.id, 'هذا الامر مخصص للادمن فقط')
        return

    bot.send_message(
        msg.chat.id,
        "━━━━━━━━━━━━━━━━━━━━\n"
                "✨ *لوحة تحكم الأدمن* ✨\n"
                '━━━━━━━━━━━━━━━━━━━━\n',
        reply_markup=get_admin_menu()
    )
    
    
    
    

@bot.message_handler(commands=['start'])
def start_commands(msg):
    user = msg.from_user.first_name
    user_id = msg.from_user.id

    
    if user_id in bot_data.get("banned", []):
        bot.send_message(msg.chat.id, "🚫 لقد تم حظرك من استخدام هذا البوت.")
        return

    
    if user_id not in bot_data['users']:
        bot_data['users'].append(user_id)
        save_data(bot_data)

    
    if bot_data.get("bot_status", "on") != "on" and not is_admin(user_id):
        bot.send_message(msg.chat.id, "🚫 البوت متوقف حاليًا.")
        return

  
    not_subscribed = []
    for channel in bot_data['force_subscribe_channels']:
        try:
            member = bot.get_chat_member(channel, user_id)
            if member.status not in ['member', 'administrator', 'creator']:
                not_subscribed.append(channel)
        except Exception as e:
            print(f"⚠️ خطأ في التحقق من {channel}: {e}")
            not_subscribed.append(channel)

    if not_subscribed:
        bot.send_message(
            msg.chat.id,
            "🔒 يجب عليك الاشتراك في القنوات التالية لاستخدام البوت:",
            reply_markup=get_force_subscribe_keyboard()
        )
        return
        
        
    markup = InlineKeyboardMarkup(row_width=1)
        
    btn_add = InlineKeyboardButton(
    "➕ إضافة البوت لمجموعة", 
    url=f"https://t.me/{bot.get_me().username}?startgroup=true&admin=post_messages+delete_messages"
)


    btn_my_groups = types.InlineKeyboardButton("📋 مجموعاتي المُضافة", callback_data="show_my_groups")
    markup.add(btn_add, btn_my_groups)
        
    bot.send_message(msg.chat.id, f"اهلا وسهلا بك يا {user} في بوت الاقتباسات... بعد اضافتي للمجموعة ارسل فيها امر 'تفعيل'\n\nتحكم في البوت عبر الازرار في الاسفل👇🏻", reply_markup=markup)
    
    
    
    
@bot.callback_query_handler(func=lambda call: True)
def handle_all_callbacks(call):
    user_id = call.from_user.id
    data = call.data
    data_group = load_data_group()

    if not is_admin(user_id) and data != "check_subscription":
        bot.answer_callback_query(call.id, "❌ هذا الخيار مخصص للإداريين فقط.", show_alert=True)
        return
        

    if data == "users":
        bot.edit_message_text(
    chat_id=call.message.chat.id,
    message_id=call.message.message_id,
    text="👥 إدارة المستخدمين:",
    reply_markup=users_menu()
)
        
        
    elif data == "ban_user":
    	msg = bot.send_message(call.message.chat.id, "🚫 أرسل الآن ID العضو الذي تريد حظره:")
    	bot.register_next_step_handler(msg, process_ban_user)

    elif data == "unban_user":
    	msg = bot.send_message(call.message.chat.id, "✅ أرسل الآن ID العضو الذي تريد فك حظره:")
    	bot.register_next_step_handler(msg, process_unban_user)

    elif data == "add_admin":
    	msg = bot.send_message(call.message.chat.id, "👑 أرسل ID العضو الذي تريد ترقيته إلى أدمن:")
    	bot.register_next_step_handler(msg, process_add_admin)

    elif data == "remove_admin":
    	msg = bot.send_message(call.message.chat.id, "🗑️ أرسل ID الأدمن الذي تريد حذفه:")
    	bot.register_next_step_handler(msg, process_remove_admin)
        
        
        

    elif data == "admin_broadcast":
        msg = bot.send_message(call.message.chat.id, "📝 أرسل الرسالة التي تريد إذاعتها الآن:")
        bot.register_next_step_handler(msg, broadcast_message)

    elif data == "stats":
        total_users = len(bot_data['users'])
        total_channels = len(bot_data['force_subscribe_channels'])
        bot_status = bot_data.get("bot_status", "on")
        bot.send_message(call.message.chat.id, f"📊 الإحصائيات:\n\n👥 المستخدمون: {total_users}\n📡 القنوات: {total_channels}\n⚙️ الحالة: {'✅ يعمل' if bot_status == 'on' else '❌ متوقف'}")

    elif data == "bot_off":
        bot_data["bot_status"] = "off"
        save_data(bot_data)
        bot.send_message(call.message.chat.id, "❌ تم إيقاف البوت.")

    elif data == "bot_on":
        bot_data["bot_status"] = "on"
        save_data(bot_data)
        bot.send_message(call.message.chat.id, "✅ تم تشغيل البوت.")
        
    
    elif data == "subscribed":
        msg = bot.edit_message_text(
    chat_id=call.message.chat.id,
    message_id=call.message.message_id,
    text="🔗 إدارة الاشتراك الإجباري:",
    reply_markup=subscribed_menu()
)
        
    elif data == "add_channel":
    	msg = bot.send_message(call.message.chat.id, "📝 أرسل اسم المستخدم الخاص بالقناة (مثال: @channel):")
    	bot.register_next_step_handler(msg, process_channel_add)
    
    
    elif data == "list_channels":
    	channels = bot_data.get("force_subscribe_channels", [])
    	if not channels:
    		bot.send_message(call.message.chat.id, "📭 لا توجد قنوات حالياً.")
    	else:
            markup = InlineKeyboardMarkup()
            for ch in channels:
            	markup.add(InlineKeyboardButton(f"🗑️ حذف {ch}", callback_data=f"delch|{ch}"))
            	bot.send_message(call.message.chat.id, "📋 القنوات الحالية:", reply_markup=markup)
            	
    elif data.startswith("delch|"):
    	ch = data.split("|")[1]
    	if ch in bot_data['force_subscribe_channels']:
    	 bot_data['force_subscribe_channels'].remove(ch)
    	 save_data(bot_data)
    	 bot.answer_callback_query(call.id, f"🗑️ تم حذف {ch}")
    	 bot.edit_message_text("✅ تم حذف القناة.", call.message.chat.id, call.message.message_id)
    	else:
        	bot.answer_callback_query(call.id, "⚠️ القناة غير موجودة.")
    

    elif data == "check_subscription":
        not_subscribed = []
        for channel in bot_data['force_subscribe_channels']:
            try:
                member = bot.get_chat_member(channel, user_id)
                if member.status not in ['member', 'administrator', 'creator']:
                    not_subscribed.append(channel)
            except Exception as e:
                print(f"⚠️ خطأ في التحقق من {channel}: {e}")
                not_subscribed.append(channel)

        if not_subscribed:
            bot.answer_callback_query(call.id, "❗ لم تشترك في جميع القنوات بعد.", show_alert=True)
        else:
            bot.answer_callback_query(call.id, "✅ تم التحقق من الاشتراك بنجاح!", show_alert=True)
            bot.send_message(call.message.chat.id, "🎉 شكرًا لاشتراكك! يمكنك الآن استخدام البوت.")
            
    
    elif data == "back":
    	if is_admin(user_id):
    		bot.send_message(
        		call.message.chat.id,
        "━━━━━━━━━━━━━━━━━━━━\n"
                "✨ *لوحة تحكم الأدمن* ✨\n"
                '━━━━━━━━━━━━━━━━━━━━\n',
        reply_markup=get_admin_menu()
    )
    
    
        # 1. زر عرض المجموعات التي فعلها    
    if data == "show_my_groups":
        data_group = load_data_group()
        markup = InlineKeyboardMarkup()
        found = False
        for gid, info in data_group.items():
            if info.get("added_by") == user_id:
                markup.add(InlineKeyboardButton(f"👥 {info['group_name']}", callback_data=f"manage_{gid}"))
                found = True
        
        markup.add(InlineKeyboardButton("⬅️ رجوع للقائمة الرئيسية", callback_data="back_to_start"))
        
        if found:
            bot.edit_message_text("اختر المجموعة لإدارتها:", call.message.chat.id, call.message.message_id, reply_markup=markup)
        else:
            bot.edit_message_text("لم تقم بتفعيل أي مجموعة بعد.", call.message.chat.id, call.message.message_id, reply_markup=markup)
        return

    elif data == "back_to_start":
        markup = InlineKeyboardMarkup(row_width=1)
        btn_add = InlineKeyboardButton("➕ إضافة البوت لمجموعة", url=f"https://t.me/{bot.get_me().username}?startgroup=true&admin=post_messages+delete_messages")
        btn_my_groups = InlineKeyboardButton("📋 مجموعاتي المُضافة", callback_data="show_my_groups")
        markup.add(btn_add, btn_my_groups)
        bot.edit_message_text("أهلاً بك في بوت الأذكار 🌸\nإدارة كاملة لمجموعاتك من هنا.", call.message.chat.id, call.message.message_id, reply_markup=markup)
        return

    elif data.startswith(("manage_", "time_", "deleted_group_", "set_")):
        data_group = load_data_group()
        
        if data.startswith("manage_"):
            group_id = data.replace("manage_", "")
            info = data_group.get(group_id)
            if not info: return
            markup = InlineKeyboardMarkup(row_width=2)
            markup.add(InlineKeyboardButton("⏱️ ضبط الوقت", callback_data=f"time_{group_id}"),
                       InlineKeyboardButton("❌ حذف", callback_data=f"deleted_group_{group_id}"))
            markup.add(InlineKeyboardButton("⬅️ رجوع", callback_data="show_my_groups"))
            bot.edit_message_text(f"إدارة: {info['group_name']}\nالإرسال كل: {info['interval']} دقيقة", 
                                  call.message.chat.id, call.message.message_id, reply_markup=markup)
        
        elif data.startswith("time_"):
            group_id = data.split("_")[1]
            markup = InlineKeyboardMarkup(row_width=3)
            options = [1, 5, 10, 30, 60, 120]
            btns = [InlineKeyboardButton(f"{o}د", callback_data=f"set_{group_id}_{o}") for o in options]
            markup.add(*btns)
            markup.add(InlineKeyboardButton("⬅️ رجوع", callback_data=f"manage_{group_id}"))
            bot.edit_message_text("اختر مدة إرسال الأذكار:", call.message.chat.id, call.message.message_id, reply_markup=markup)

        elif data.startswith("set_"):
            parts = data.split("_")
            group_id = parts[1]
            interval = parts[2]
            if group_id in data_group:
                data_group[group_id]["interval"] = int(interval)
                save_data_group(data_group)
                bot.answer_callback_query(call.id, f"✅ تم الضبط: كل {interval} دقيقة", show_alert=True)
                
                markup = InlineKeyboardMarkup()
                markup.add(InlineKeyboardButton("⬅️ رجوع للإدارة", callback_data=f"manage_{group_id}"))
                bot.edit_message_text(f"✅ تم تحديث وقت الإرسال إلى {interval} دقيقة بنجاح!", call.message.chat.id, call.message.message_id, reply_markup=markup)

        elif data.startswith("deleted_group_"):
            group_id = data.replace("deleted_group_", "")
            if group_id in data_group:
                del data_group[group_id]
                save_data_group(data_group)
                bot.answer_callback_query(call.id, "✅ تم حذف المجموعة بنجاح", show_alert=True)
                
                markup = InlineKeyboardMarkup()
                markup.add(InlineKeyboardButton("⬅️ رجوع لمجموعاتي", callback_data="show_my_groups"))
                bot.edit_message_text("🗑️ تم حذف المجموعة وتوقف الأذكار فيها بنجاح.", call.message.chat.id, call.message.message_id, reply_markup=markup)
            else:
                bot.answer_callback_query(call.id, "⚠️ المجموعة محذوفة بالفعل.")
        return

   
    	
    	
    	
    	
    	

    
        
        
        
def broadcast_message(message):
    if not is_admin(message.from_user.id):
        return
    count = 0
    for user_id in bot_data['users']:
        try:
            bot.send_message(user_id, message.text)
            count += 1
        except:
            continue
    bot.send_message(message.chat.id, f"✅ تم إرسال الإذاعة إلى {count} مستخدم.")
    


def process_channel_add(message):
    if not is_admin(message.from_user.id):
        return
    username = message.text.strip()
    if not username.startswith("@"):
        bot.reply_to(message, "❗ يجب أن يبدأ اسم المستخدم بـ @")
        return
    if username in bot_data['force_subscribe_channels']:
        bot.reply_to(message, "⚠️ القناة موجودة بالفعل.")
    else:
        bot_data['force_subscribe_channels'].append(username)
        save_data(bot_data)
        bot.reply_to(message, f"✅ تمت إضافة القناة {username} بنجاح.")
        



def process_ban_user(message):
    try:
        user_id = int(message.text.strip())
        if user_id not in bot_data.get("banned", []):
            bot_data.setdefault("banned", []).append(user_id)
            save_data(bot_data)
            bot.reply_to(message, f"🚫 تم حظر المستخدم {user_id}.")
        else:
            bot.reply_to(message, "⚠️ المستخدم محظور بالفعل.")
    except:
        bot.reply_to(message, "❗ تأكد من كتابة ID صحيح.")

def process_unban_user(message):
    try:
        user_id = int(message.text.strip())
        if user_id in bot_data.get("banned", []):
            bot_data["banned"].remove(user_id)
            save_data(bot_data)
            bot.reply_to(message, f"✅ تم فك الحظر عن المستخدم {user_id}.")
        else:
            bot.reply_to(message, "⚠️ هذا المستخدم غير محظور.")
    except:
        bot.reply_to(message, "❗ تأكد من كتابة ID صحيح.")

def process_add_admin(message):
    try:
        user_id = int(message.text.strip())
        if user_id not in bot_data['admins']:
            bot_data['admins'].append(user_id)
            save_data(bot_data)
            bot.reply_to(message, f"👑 تم إضافة {user_id} كأدمن.")
        else:
            bot.reply_to(message, "⚠️ هذا المستخدم أدمن بالفعل.")
    except:
        bot.reply_to(message, "❗ تأكد من كتابة ID صحيح.")

def process_remove_admin(message):
    try:
        user_id = int(message.text.strip())
        if user_id == ADMIN_ID:
            bot.reply_to(message, "❌ لا يمكن حذف الأدمن الرئيسي.")
            return
        if user_id in bot_data['admins']:
            bot_data['admins'].remove(user_id)
            save_data(bot_data)
            bot.reply_to(message, f"🗑️ تم حذف الأدمن {user_id}.")
        else:
            bot.reply_to(message, "⚠️ هذا المستخدم ليس أدمن.")
    except:
        bot.reply_to(message, "❗ تأكد من كتابة ID صحيح.")
		
	
#=============================#




#========{قسم بوت الاقتباسات}========#


import telebot
from telebot import types
import random
import time
import threading
import json
import os




DATA_FILE_GROUP = 'groups_data.json'










EKTBASAT = [
    "الخيال أهم من المعرفة، فالمعرفة محدودة بينما الخيال يحيط بالعالم. - ألبرت أينشتاين",
    "لا يهم كم أنت بطيء في تقدمك، ما دام أنك لا تتوقف. - كونفوشيوس",
    "النجاح هو القدرة على الانتقال من فشل إلى فشل دون فقدان الحماس. - وينستون تشرشل",
    "السر في المضي قدماً هو البدء. - مارك توين",
    "عقلك هو المغناطيس الذي يجذب إليك كل ما تفكر فيه، فاجعل أفكارك إيجابية.",
    "ليس من الضروري أن تكون عظيماً لتبدأ، ولكن يجب أن تبدأ لتكون عظيماً.",
    "الحياة ليست بحثاً عن الذات، ولكنها صنع للذات. - برنارد شو",
    "الوقت الذي تستمتع بإضاعته ليس وقتاً ضائعاً. - برتراند راسل",
    "ما تراه يعتمد بشكل أساسي على ما تبحث عنه.",
    "التجربة هي المعلم القاسي، لأنها تعطيك الاختبار أولاً ثم الدرس ثانياً.",
    "الفشل هو ببساطة فرصة للبدء من جديد، لكن هذه المرة بذكاء أكبر. - هنري فورد",
    "كلما قرأت أكثر، عرفت أشياء أكثر. - دكتور سوس",
    "المرء حيث يضع نفسه، فكن في القمة دائماً.",
    "إذا كنت تريد أن تعيش حياة سعيدة، فاربطها بهدف وليس بأشخاص أو أشياء.",
    "العبقرية هي 1% إلهام و99% جهد وعرق جبين. - توماس إديسون",
    "تعلم من الأمس، عِش لليوم، وتطلع للغد. - ألبرت أينشتاين",
    "العوائق هي تلك الأشياء المخيفة التي تراها عندما ترفع عينيك عن هدفك.",
    "لا تذهب حيث يقودك الطريق، بل اذهب حيث لا يوجد طريق واترك أثراً.",
    "الصمت هو أبلغ رد على التفاهات.",
    "الإرادة القوية تقصر المسافات.",
    "الإبداع هو أن يرى الإنسان ما يراه الجميع، ويفكر بما لم يفكر به أحد.",
    "الجودة ليست فعلاً، بل هي عادة. - أرسطو",
    "التعلم لا ينتهي أبداً. - ليوناردو دا فينشي",
    "كل ما يمكنك تخيله هو حقيقة. - بابلو بيكاسو",
    "العمل الجاد يهزم الموهبة عندما لا تعمل الموهبة بجد.",
    "لا تقاس العظمة بما يملكه الشخص، بل بما يقدمه.",
    "الشخص الذي لم يخطئ أبداً هو الشخص الذي لم يجرب شيئاً جديداً.",
    "القاموس هو المكان الوحيد الذي يأتي فيه النجاح قبل العمل.",
    "التفاؤل هو الإيمان الذي يؤدي إلى الإنجاز.",
    "إذا كنت تستطيع حلم ذلك، يمكنك تحقيقه. - والت ديزني",
    "ثق بنفسك، فأنت تعرف أكثر مما تعتقد.",
    "العلم قوة، ولكن التطبيق هو القوة الحقيقية.",
    "القراءة تصنع إنساناً كاملاً، والمشورة تصنع إنساناً مستعداً.",
    "ليس هناك تحدٍ أكبر من تحسين ذاتك وتطويرها.",
    "أفضل طريقة للتنبؤ بالمستقبل هي أن تخترعه. - بيتر دراكر",
    "التميز لا يكون أبداً وليد الصدفة، بل هو نتيجة جهد صادق.",
    "كن شجاعاً بما يكفي لتعيش الحياة التي تحلم بها.",
    "العقل مثل المظلة، لا يعمل إلا إذا كان مفتوحاً.",
    "النجاح ليس مفتاح السعادة، بل السعادة هي مفتاح النجاح.",
    "الأفعال تتحدث بصوت أعلى من الكلمات.",
    "لا تبحث عن الأخطاء، بل ابحث عن العلاج. - هنري فورد",
    "أعظم ضعف لنا يكمن في الاستسلام. - توماس إديسون",
    "كل إنجاز يبدأ بقرار التجربة.",
    "توقف عن قول 'أتمنى' وابدأ بقول 'سأفعل'.",
    "الصعاب هي ما تجعل الحياة مثيرة للاهتمام.",
    "الفرق بين العادي والمميز هو ذلك القليل الإضافي.",
    "لا تنتظر الفرصة، بل اصنعها.",
    "أنت تعيش مرة واحدة فقط، ولكن إذا عشتها بشكل صحيح، فمرة واحدة تكفي.",
    "كن ودوداً مع الجميع، ولكن قريباً من القليل.",
    "العطاء دون طلب يكون أعظم.",
    "الجاهل يؤكد، والعالم يشك، والعاقل يتروى. - أرسطو",
    "الابتسامة هي اللغة الوحيدة التي لا تحتاج إلى ترجمة.",
    "أن تضيء شمعة صغيرة خير لك من أن تنفق عمرك تلعن الظلام.",
    "لا تجعل ثيابك أغلى شيء فيك، حتى لا تجد نفسك يوماً أرخص مما ترتدي.",
    "الحياة شعلة، إما أن نحترق بنارها أو نطفئها ونعيش في الظلام.",
    "القلوب مزارع، فازرع فيها الكلمة الطيبة.",
    "من أراد النجاح في هذا العالم عليه أن يستعد لتقبل النقد.",
    "الذكاء هو القدرة على التكيف مع التغيير. - ستيفن هوكينج",
    "لا تطلب سرعة العمل، بل اطلب جودته؛ فالناس لا يسألون عن مدة إنجازه، بل ينظرون إلى إتقانه.",
    "الكتب هي الطائرة والقطار والطريق، إنها الوجهة والرحلة. - آنا كويندلن",
    "العقل القوي دائماً ما يجد سبباً للأمل.",
    "السر ليس في الحصول على ما تريد، بل في الاستمتاع بما لديك.",
    "كل إنسان يرى العالم من زاوية تفكيره، فصحح تفكيرك لترى العالم أجمل.",
    "العقبات هي تلك الأشياء التي تراها عندما تفقد تركيزك عن هدفك.",
    "لا يوجد إنسان ضعيف، ولكن يوجد إنسان يجهل مواطن قوته.",
    "الصداقة الحقيقية لا تغيب مثلما تغيب الشمس، بل تدوم وتكبر.",
    "قطرة المطر تحفر في الصخر، ليس بالعنف ولكن بالتكرار.",
    "إذا لم تكن تعرف إلى أين تذهب، فكل الطرق ستؤدي بك إلى هناك.",
    "المعرفة بضاعة لا تفنى، بل تزيد بالإنفاق.",
    "الكلمة الطيبة ليست سهماً، ولكنها تخترق القلب.",
    "لا تحكم على الكتاب من غلافه، ولا على الشخص من مظهره.",
    "الوقت هو العملة الوحيدة التي تملكها، فأنفقها بحكمة.",
    "أعظم ثورة في جيلنا هي اكتشاف أن البشر يمكنهم تغيير حياتهم بتغيير مواقفهم العقلية.",
    "الناجح هو من يستطيع بناء مؤسسة من الحجارة التي رماها الآخرون عليه.",
    "من يخشى السؤال يخجل من التعلم.",
    "ليس العيب في أن نسقط، بل العيب في ألا ننهض.",
    "الحياة مغامرة جريئة أو لا شيء على الإطلاق. - هيلين كيلر",
    "العمل بغير إخلاص كالمسافر يملأ جرابه رملاً يثقله ولا ينفعه.",
    "كن كالشجر؛ يرميه الناس بالحجر ويرميهم بأطيب الثمر.",
    "السعادة لا تعتمد على من أنت وماذا تملك، بل تعتمد فقط على ما تفكر فيه.",
    "من يعش في خوف لن يكون حراً أبداً. - هوراس",
    "الفعل هو المفتاح الأساسي لكل نجاح. - بابلو بيكاسو",
    "أنت اليوم حيث قادتك أفكارك، وستكون غداً حيث تأخذك أفكارك.",
    "الصدق هو الفصل الأول في كتاب الحكمة. - توماس جيفرسون",
    "لا تبحث عن السعادة، بل اصنعها بداخلك.",
    "من لم يتعلم من الماضي، لن يفهم الحاضر، ولن يبني المستقبل.",
    "الإبداع هو الذكاء وهو يستمتع بوقت عمله. - ألبيرت أينشتاين",
    "الأخطاء هي دروس في طريق الإنجاز.",
    "لا تنتظر الظروف المثالية، بل اصنعها بنفسك.",
    "الشجاعة هي الصمود أمام الخوف، وليست غياب الخوف.",
    "التركيز هو سر القوة في كل عمل.",
    "كن بسيطاً تكن أجمل.",
    "العطاء يمنحك سعادة أكبر من الأخذ.",
    "الهدوء قوة في زمن الضجيج.",
    "من يتوكل على عقله يضل، ومن يتوكل على ماله يقل، ومن يتوكل على الله يوفق.",
    "الثقة بالنفس هي أول أسرار النجاح.",
    "لا تضيع وقتك في شرح نفسك للآخرين، من يحبك سيفهمك.",
    "القوة لا تأتي من القدرة الجسدية، بل من الإرادة التي لا تقهر.",
    "الأحلام لا تتحقق بالأمنيات، بل بالعمل الجاد.",
    "اجعل من خيباتك دروساً، ومن نجاحاتك منطلقاً.",
    "الذكاء هو القدرة على حذف ما لا يهم. - إيريك شمت",
    "لا تقاس العقول بالأعمار، فكم من صغير عقله بارع وكم من كبير عقله فارغ.",
    "النجاح ليس في عدم السقوط، بل في النهوض كلما سقطنا.",
    "من أراد أن يخطو بثقة، فعليه أن يتعلم الصمت أولاً.",
    "الفرص لا تأتي بالصدفة، نحن من نصنعها بالعمل والاجتهاد.",
    "الحياة كركوب الدراجة، لكي تحافظ على توازنك يجب أن تستمر في الحركة. - ألبرت أينشتاين",
    "الجمال في اللسان والكمال في العقل.",
    "ليس كل من ابتعد خائناً، فربما ابتعد ليبحث عن نفسه.",
    "الشك بداية الحكمة. - رينيه ديكارت",
    "كن في الحرب صخرة، وفي السلم زهرة.",
    "أعظم الأخطاء هو ألا تدرك أنك قد أخطأت.",
    "التعليم هو أقوى سلاح يمكنك استخدامه لتغيير العالم. - نيلسون مانديلا",
    "السعادة هي أن يكون لديك ما تفعله، ومن تحبه، وما تطمح إليه.",
    "العقل الفارغ هو مختبر الشيطان.",
    "الكلمة التي تخرج من القلب تدخل القلب، والتي تخرج من اللسان لا تتجاوز الأذنين.",
    "لا تضيع وقتك في تحطيم الجدران، حاول أن تجد الباب.",
    "الرجل العظيم هو من يشعر الآخرين بأنهم عظماء في حضوره.",
    "التواضع هو قمة الفخامة.",
    "لا تحاول أن تكون ناجحاً فقط، بل حاول أن تكون ذا قيمة. - ألبيرت أينشتاين",
    "العزيمة هي ما تجعل المستحيل ممكناً.",
    "من يمتلك الإرادة يمتلك العالم.",
    "الصداقة تبدأ عندما تشعر أنك صادق مع الآخر دون أقنعة.",
    "الوقت هو المادة التي صنعت منها الحياة. - بنجامين فرانكلين",
    "القراءة هي رحلة عبر الزمن والمكان وأنت في مكانك.",
    "كل إنسان فنان حتى يخبره المجتمع أنه ليس كذلك.",
    "الهدوء هو لغة الأقوياء.",
    "الألم يصنع التغيير، والتغيير يصنع القوة.",
    "من لا يجرؤ على المخاطرة لن يحقق شيئاً في حياته.",
    "العلم يبني بيوتاً لا عماد لها، والجهل يهدم بيت العز والكرم.",
    "الحقيقة تظل حقيقة حتى لو لم يصدقها أحد.",
    "الاعتذار هو العطر الذي يزيل رائحة الخطأ.",
    "لا تنظر إلى الخلف، أنت لن تسير في ذلك الاتجاه.",
    "الإنجازات الكبيرة تبدأ بأحلام صغيرة.",
    "الاستقامة هي أقصر طريق للنجاح.",
    "من يحب عمله لا يعمل يوماً واحداً في حياته.",
    "البساطة هي جوهر الرقي.",
    "العقل السليم في الجسم السليم.",
    "لا تحزن إذا لم يقدر أحد تعبك، فالطبيعة لا تتوقف عن الجمال رغم انشغال البشر.",
    "كل صباح هو فرصة جديدة لتكون شخصاً أفضل.",
    "العالم كتاب، ومن لا يسافر لا يقرأ إلا صفحة واحدة منه. - القديس أغسطينوس",
    "الثقافة هي ما يبقى بعد أن ننسى كل ما تعلمناه في المدرسة.",
    "العمل الجماعي يحول الأحلام إلى حقيقة.",
    "كن كالبحر، هادئاً من الخارج وعميقاً من الداخل.",
    "اللسان الطويل دلالة على اليد القصيرة.",
    "من يطلب العظمة عليه بالصبر.",
    "الرضا هو الغنى الحقيقي.",
    "لا تجعل خوفك يقرر مستقبلك.",
    "الخسارة الحقيقية هي التوقف عن المحاولة.",
    "التجربة خير برهان.",
    "كن أنت النسخة الأفضل من نفسك.",
    "الذكاء هو سرعة ملاحظة التشابه بين الأشياء المختلفة. - هوراس",
    "لا تجعل خوفك من الفشل أكبر من حماسك للنجاح.",
    "أفضل انتقام هو النجاح الباهر.",
    "السر في العيش بسعادة هو أن يكون لديك قلب يغفر وعقل ينسى.",
    "من أراد أن يحرك العالم، عليه أن يحرك نفسه أولاً. - سقراط",
    "الجمال بلا طيبة كالبيت بلا أساس.",
    "ليس هناك مستحيل لمن يحاول.",
    "العقبات هي ما تراه عندما تحيد بنظرك عن الهدف.",
    "لا تقاس الثروة بما تملك، بل بما يمكنك الاستغناء عنه.",
    "أعظم متعة في الحياة هي فعل ما يقول الناس إنك لا تستطيع فعله.",
    "الكلمة الطيبة هي مفتاح القلوب المغلقة.",
    "التجربة هي مشط تعطينا إياه الحياة عندما نكون قد فقدنا شعرنا.",
    "من يهزم نفسه فهو أقوى من الذي يهزم جيشاً.",
    "القراءة هي نافذة تطل منها على عقول الآخرين.",
    "لا تمدح يوماً قبل أن ينتهي.",
    "من لا يرتكب الأخطاء لا يفعل شيئاً على الإطلاق.",
    "الحكمة هي أن تعرف متى تتكلم ومتى تصمت.",
    "الناجحون لا يولدون، بل يُصنعون بالجهد والتعب.",
    "لا تبنِ أحلامك على رمال متحركة.",
    "الإبداع هو رؤية المألوف بطريقة غير مألوفة.",
    "الهدوء هو أقوى سلاح في مواجهة الضجيج.",
    "كن كالمسمار، كلما زاد الطرق عليه زاد ثباتاً.",
    "العمل بلا هدف كالسفر بلا وجهة.",
    "الابتسامة هي المسافة الأقصر بين شخصين.",
    "من يزرع المعروف يحصد الشكر.",
    "العقل زينة، والجهل شين.",
    "لا تترك للغد ما يمكنك القيام به اليوم.",
    "الصبر مر، ولكن ثمرته حلوة.",
    "من جد وجد، ومن زرع حصد.",
    "كن في الحياة كالمصور، ركز على الإيجابيات واحذف السلبيات.",
    "الحقيقة جراحة مؤلمة، لكنها تشفي.",
    "لا تحكم على الآخرين قبل أن تمشي ميلاً في حذائهم.",
    "الوقت من ذهب، إن لم تقطعه قطعك.",
    "من يطلب العلى سهر الليالي.",
    "الخوف من الفشل هو العائق الوحيد أمام النجاح.",
    "كن وفياً لنفسك أولاً.",
    "التميز هو أن تفعل الأشياء العادية بطريقة غير عادية.",
    "العلم نور، والجهل ظلام.",
    "لا تجعل الماضي يحكم مستقبلك.",
    "أنت قائد سفينتك الخاصة، فلا تدع الآخرين يمسكون بالمقود.",
    "الاعتراف بالحق فضيلة.",
    "من شب على شيء شاب عليه.",
    "الحرية هي القدرة على قول 'لا' للخطأ.",
    "البساطة هي قمة التعقيد. - ليوناردو دا فينشي",
    "لا تقارن بدايتك بنهاية الآخرين.",
    "كل إنجاز عظيم كان في البداية مجرد حلم.",
    "السعادة هي قرار وليست ظروفاً.",
    "من أراد القمة، عليه أن يتحمل مشقة الصعود.",
    "الذكاء الحقيقي هو أن تعرف أنك لا تعرف كل شيء.",
    "كن لطيفاً، فالكل يمر بمعركة لا تعرف عنها شيئاً.",
    "السر في المضي قدماً هو أن تبدأ قبل أن تشعر أنك مستعد.",
    "لا تقاس العظمة بما تبدأ به، بل بما تنهيه.",
    "الذكاء هو القدرة على رؤية الحل قبل وقوع المشكلة.",
    "كن كالساعة، دقيقاً في مواعيدك ومنظماً في حياتك.",
    "الفشل هو توابل النجاح التي تعطيه نكهة خاصة.",
    "الكتب هي ثروة العالم المخزونة.",
    "العمل الجاد هو الجسر بين الأحلام والواقع.",
    "لا تكن صلبًا فتكسر، ولا لينًا فتعصر.",
    "الحياة ليست انتظار العاصفة لتعبر، بل تعلم الرقص تحت المطر.",
    "من أراد أن يكون قائداً، عليه أن يكون خادماً للجميع أولاً.",
    "الصدق هو أرخص وسيلة للعيش بكرامة.",
    "لا تجعل أحلامك مجرد أماني، اجعلها خططاً.",
    "العقل هو المكنسة التي تنظف غبار الأفكار القديمة.",
    "الكلمة الطيبة تجبر القلوب المنكسرة.",
    "من يطلب الكمال يظل وحيداً.",
    "التعلم من تجارب الآخرين اختصار للعمر.",
    "لا تبنِ جسوراً لمن لا يستحق العبور.",
    "القوة الحقيقية هي أن تبتسم وأنت في قمة الألم.",
    "التواضع يرفع صاحبه والغرور يهوي به.",
    "كل جرح هو درس، وكل درس هو تغيير.",
    "من لا يقدر القليل لا يستحق الكثير.",
    "العلم سلاح لا يصدأ.",
    "كن كالنخلة، ترمى بالحجر وتعطي أطيب الثمر.",
    "الوقت هو الأثر الوحيد الذي لا يمكن استعادته.",
    "النجاح هو أن تحب ما تفعل.",
    "البساطة هي سر الجمال في كل شيء.",
    "لا تشرح نفسك لأحد، أفعالك ستتحدث عنك.",
    "السكوت عن الأحمق هو أفضل جواب.",
    "من يزرع الأمل يحصد السعادة.",
    "التفاؤل هو وقود الروح.",
    "لا تقارن حياتك بحياة الآخرين، فأنت لا تعرف رحلتهم.",
    "التميز هو أن تكون مختلفاً بطريقتك الخاصة.",
    "أعظم ثروة هي العافية.",
    "من يملك القناعة يملك كل شيء.",
    "لا تترك أهدافك لأنها تحتاج وقتاً، فالوقت سيمضي في كل الأحوال.",
    "العمل بصمت هو أبلغ رد على المشككين.",
    "كن وفياً لوعودك، فكلمتك هي ميزانك.",
    "الحقيقة كالشمس لا يمكن تغطيتها بالغربال.",
    "الذكاء العاطفي هو سر النجاح في العلاقات.",
    "لا تجعل هاتفك يسرق حياتك الاجتماعية.",
    "القراءة هي طعام العقل.",
    "من يطلب العلم يجد الطريق.",
    "الاعتذار قوة وليس ضعفاً.",
    "كن صبوراً، فالأشياء الجميلة تأخذ وقتاً.",
    "الإبداع لا حدود له إلا في عقلك.",
    "الحياة مدرسة، والأيام دروس.",
    "الناجح هو من يصنع من الليمون الحامض شراباً حلواً.",
    "لا تحزن على ما فات، فكر فيما هو آت.",
    "كن أنت النور في حياة الآخرين.",
    "الاستقامة هي أقصر الطرق إلى الهدف.",
    "السر في النجاح هو أن تفعل الأشياء العادية بطريقة غير عادية. - ألبيرت أينشتاين",
    "لا تضيع وقتك في ضرب الجدران، بل حاول تحويلها إلى أبواب.",
    "الذكاء هو القدرة على التكيف مع التغيير. - ستيفن هوكينج",
    "الفرص لا تحدث من تلقاء نفسها، بل أنت من يصنعها.",
    "الخوف من الفشل هو أكبر عائق أمام النجاح.",
    "كن شجاعاً بما يكفي لتعيش الحياة التي اخترتها لنفسك.",
    "التميز ليس فعلاً، بل هو عادة. - أرسطو",
    "ليس هناك تحدٍ أكبر من تحسين ذاتك.",
    "العقل مثل العضلة، كلما مرنته أصبح أقوى.",
    "الحياة تبدأ من حيث تنتهي منطقة راحتك.",
    "لا تحلم بالنجاح، بل اعمل من أجله.",
    "الابتسامة هي أفضل مكياج يمكن أن ترتديه المرأة.",
    "الكلمة الطيبة هي أرخص هدية وأغلى أثر.",
    "من لا يجرؤ على الفشل لن يحقق العظمة أبداً.",
    "اجعل من خيباتك دروساً لمستقبلك.",
    "السعادة ليست وجهة نصل إليها، بل هي طريقة سفر.",
    "كل إنجاز عظيم كان في البداية فكرة بسيطة.",
    "العطاء هو سر السعادة الحقيقية.",
    "كن أنت التغيير الذي تريد أن تراه في العالم.",
    "الزمن لا يغير أحداً، بل يظهر حقيقة الأشخاص.",
    "لا تقارن نفسك بالآخرين، بل قارن نفسك بمن كنت عليه بالأمس.",
    "الثقة بالنفس هي أولى خطوات النجاح.",
    "السكوت أحياناً يكون أبلغ من الكلام.",
    "من يزرع المعروف يحصد المحبة.",
    "الاعتذار لا يعني دائماً أنك على خطأ، بل يعني أنك تقدر العلاقة أكثر.",
    "القراءة هي غذاء الروح وعماد العقل.",
    "لا تدع الماضي يسرق منك الحاضر.",
    "أنت تعيش مرة واحدة، ولكن إذا عشتها جيداً فمرة واحدة تكفي.",
    "كن كالمطر، أينما وقع نفع.",
    "الصبر مفتاح الفرج والنجاح.",
    "الحقيقة دائماً تنتصر في النهاية.",
    "لا تجعل هاتفك ينسيك من هم حولك.",
    "العمل الجماعي يحقق المستحيل.",
    "كن بسيطاً، فالبساطة هي قمة الرقي.",
    "أعظم ثروة هي القناعة.",
    "من يطلب العلى سهر الليالي.",
    "الذكاء ليس في كثرة المعلومات، بل في كيفية استخدامها.",
    "لا تحكم على الناس من مظاهرهم، فالبحار العميقة تكون هادئة.",
    "النجاح هو أن تستمر عندما يظن الجميع أنك ستتوقف.",
    "كن وفياً لأحلامك، فهي التي ستقودك.",
    "العمل بصمت يولد نتائج مدوية.",
    "الحياة مدرسة، والأيام هي المعلم.",
    "من يمتلك الإرادة يمتلك الطريق.",
    "الجمال الحقيقي ينبع من الداخل.",
    "لا تقاس الحياة بطول السنين، بل بعمق التجارب.",
    "الاستقامة هي أقصر الطرق إلى القلوب.",
    "كن نوراً في حياة من تحب.",
    "الخسارة الحقيقية هي اليأس من المحاولة.",
    "كل يوم هو صفحة جديدة في كتاب حياتك.",
    "العلم يبني بيوتاً لا عماد لها."


]





def load_data_group():
    if os.path.exists(DATA_FILE_GROUP):
        with open(DATA_FILE_GROUP, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_data_group(data):
    with open(DATA_FILE_GROUP, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
        
        
def is_admin_group(chat_id, user_id):
    if chat_id > 0: return True
    try:
        admin_list = bot.get_chat_administrators(chat_id)
        return any(admin.user.id == user_id for admin in admin_list)
    except:
        return False






def adeiah(chat_id):
	while True:
		try:
			question = random.choice(azkar)
			msg = bot.send_message(chat_id, question)
			time.sleep(3000)
		except Exception as e:
			print(f" خطأ اثناء الارسال {e}")
			time.sleep(3000)





	
	
@bot.message_handler(func=lambda m: m.text == "تفعيل")
def activate_group(message):
    if message.chat.type == 'private': 
        return
    
    if is_admin_group(message.chat.id, message.from_user.id):
        try:
            bot.delete_message(message.chat.id, message.message_id)
        except:
            pass

        data = load_data_group()
        group_id = str(message.chat.id)
        data[group_id] = {
            "group_name": message.chat.title,
            "interval": 30,
            "last_sent": time.time(),
            "added_by": message.from_user.id
        }
        save_data_group(data)
        
        sent_msg = bot.send_message(message.chat.id, f"✅ تم التفعيل بنجاح يا {message.from_user.first_name}.\n\n قم بظبط اعدادات المجموعة قي الخاص")
        
        def safe_delete(chat_id, msg_id):
            try:
                bot.delete_message(chat_id, msg_id)
            except:
                pass

        threading.Timer(5.0, safe_delete, args=(message.chat.id, sent_msg.message_id)).start()

        try:
            bot.send_message(message.from_user.id, f"تم تفعيل البوت في مجموعة [{message.chat.title}] بنجاح!")
        except:
            pass 
        
    else:
        try:
            bot.delete_message(message.chat.id, message.message_id)
        except:
            pass

def auto_sender():
    while True:
        try:
            data = load_data_group()
            now = time.time()
            changed = False
            
            
            for gid, info in list(data.items()):
                if "interval" in info and "last_sent" in info:
                    if now - info["last_sent"] >= (info["interval"] * 60):
                        try:
                            bot.send_message(int(gid), random.choice(EKTBASAT))
                            data[gid]["last_sent"] = now
                            changed = True
                        except:
                            pass
            
            if changed:
                save_data_group(data)
        except Exception as e:
            print(f"Error in auto_sender: {e}")
            
        time.sleep(20)


threading.Thread(target=auto_sender, daemon=True).start()


try:
    bot.infinity_polling(timeout=10, long_polling_timeout=5)
except Exception as e:
    print(f"Polling Error: {e}")
