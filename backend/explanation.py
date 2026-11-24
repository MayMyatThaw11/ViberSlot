"""Rule-based bilingual explanations for Viber scam predictions."""
import re

def _contains_any(text, keywords):
    return any((re.search(rf"\b{re.escape(k)}\b", text) if k.isascii() else k in text) for k in keywords)

def generate_explanation(message, prediction, confidence, url, threat_intelligence):
    text = (message or '').lower(); prediction = (prediction or '').upper(); intel = threat_intelligence or {}
    reasons_en = []; reasons_my = []; rec_en = []; rec_my = []
    if prediction == 'SCAM':
        reasons_en.append('The machine-learning model identified scam-like language patterns.')
        reasons_my.append('စက်သင်ယူမှု မော်ဒယ်က လိမ်လည်မှုနှင့် ဆင်တူသော စာသားပုံစံများကို တွေ့ရှိသည်။')
        rec_en.append('Do not click links or continue the conversation until the sender is verified.')
        rec_my.append('ပေးပို့သူကို အတည်မပြုမချင်း လင့်ခ်ကို မနှိပ်ပါနှင့်၊ စကားဝိုင်းကို မဆက်ပါနှင့်။')
    else:
        reasons_en.append('The model did not identify strong scam patterns in the message.')
        reasons_my.append('မော်ဒယ်က ဤစာတွင် ထင်ရှားသော လိမ်လည်မှု ပုံစံများကို မတွေ့ရှိပါ။')
        rec_en.append('Continue to verify unexpected requests before taking action.')
        rec_my.append('မမျှော်လင့်ထားသော တောင်းဆိုမှုများကို လုပ်ဆောင်မီ ဆက်လက်အတည်ပြုပါ။')
    if url:
        reasons_en.append('The message contains an embedded URL that should be checked before opening.')
        reasons_my.append('ဤစာတွင် ဖွင့်မီ စစ်ဆေးသင့်သော URL ပါရှိသည်။')
    if int(intel.get('malicious_count') or 0) > 0:
        count = int(intel['malicious_count']); reasons_en.append(f'Threat intelligence flagged the URL in {count} scan(s).'); reasons_my.append(f'ခြိမ်းခြောက်မှု စစ်ဆေးမှုက URL ကို {count} ကြိမ် တွေ့ရှိထားသည်။'); rec_en.append('Do not visit the URL or provide information to it.'); rec_my.append('URL သို့ မဝင်ပါနှင့်၊ အချက်အလက် မပေးပါနှင့်။')
    if 'phishing' in str(intel.get('threat_category') or '').lower():
        reasons_en.append('Threat intelligence classified the URL as related to phishing.'); reasons_my.append('ခြိမ်းခြောက်မှု အချက်အလက်အရ URL သည် phishing နှင့် ဆက်စပ်နေသည်။')
    groups = [(('money','cash'), 'The message refers to money or payment.', 'ဤစာတွင် ငွေကြေး သို့မဟုတ် ငွေပေးချေမှုကို ရည်ညွှန်းထားသည်။'), (('urgent','immediately','now'), 'Urgent wording can pressure the recipient into acting without verification.', 'အရေးတကြီး စကားလုံးများသည် အတည်မပြုဘဲ လုပ်ဆောင်စေနိုင်သည်။'), (('otp','password'), 'Requests for an OTP or password are a serious security warning sign.', 'OTP သို့မဟုတ် စကားဝှက် တောင်းခြင်းသည် လုံခြုံရေး သတိပေးချက်ကြီး ဖြစ်သည်။')]
    for keys, en, my in groups:
        if _contains_any(text, keys): reasons_en.append(en); reasons_my.append(my)
    rec_en.append('Do not provide OTPs, passwords, or account information.'); rec_my.append('OTP၊ စကားဝှက် သို့မဟုတ် အကောင့်အချက်အလက်များကို မပေးပါနှင့်။')
    rec_en.append('Verify the sender using an official contact channel.'); rec_my.append('တရားဝင် ဆက်သွယ်ရေးလမ်းကြောင်းမှ ပေးပို့သူကို အတည်ပြုပါ။')
    confidence_text = f'{confidence}%' if confidence is not None else 'not available'
    if prediction == 'SCAM':
        title_en = 'Potential scam detected'; title_my = 'လိမ်လည်မှု ဖြစ်နိုင်ခြေ တွေ့ရှိသည်'; summary_en = f'The message was classified as SCAM with {confidence_text} confidence.'; summary_my = f'ဤစာကို SCAM အဖြစ် {confidence_text} ယုံကြည်မှုဖြင့် ခွဲခြားထားသည်။'
    else:
        title_en = 'No strong scam signal detected'; title_my = 'ထင်ရှားသော လိမ်လည်မှု လက္ခဏာ မတွေ့ပါ'; summary_en = f'The message was classified as LEGITIMATE with {confidence_text} confidence.'; summary_my = f'ဤစာကို LEGITIMATE အဖြစ် {confidence_text} ယုံကြည်မှုဖြင့် ခွဲခြားထားသည်။'
    return {'myanmar': {'title': title_my, 'summary': summary_my, 'reasons': reasons_my, 'recommendations': rec_my}, 'english': {'title': title_en, 'summary': summary_en, 'reasons': reasons_en, 'recommendations': rec_en}}
