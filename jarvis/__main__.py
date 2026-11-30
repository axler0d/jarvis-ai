import argparse
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / 'state'


def confirm(title, payload):
    print('\n' + title)
    print(json.dumps(payload, ensure_ascii=False, indent=2) if not isinstance(payload, str) else payload)
    return input('\nTasdiqlash uchun HA yozing (boshqa javob = bekor): ').strip() == 'HA'


def config():
    path = ROOT / 'permissions.json'
    if not path.exists():
        raise ValueError('Avval python -m jarvis setup buyrug‘ini bajaring.')
    result = json.loads(path.read_text(encoding='utf-8'))
    threshold = result.get('speaker_threshold', 0.80)
    if not isinstance(threshold, (float, int)) or not 0.7 <= threshold <= 0.99:
        raise ValueError('speaker_threshold 0.70–0.99 oralig‘ida bo‘lsin.')
    return result


def main():
    parser = argparse.ArgumentParser(description='Bekmirza Jarvis')
    parser.add_argument('command', choices=['setup', 'grant', 'enroll', 'voice', 'text', 'check'])
    args = parser.parse_args()
    STATE.mkdir(exist_ok=True)
    if args.command == 'setup':
        p = ROOT / 'permissions.json'
        if p.exists():
            print('Sozlamalar mavjud. O‘zgartirilmadi.')
        else:
            p.write_text(json.dumps({'speaker_threshold': 0.80, 'grants': []}, indent=2), encoding='utf-8')
            print('Tayyor. Endi python -m jarvis grant orqali papka tanlang.')
        return
    settings = config()
    if args.command == 'grant':
        raw = input('Ruxsat beriladigan papkaning to‘liq yo‘li: ').strip().strip('"')
        p = Path(raw).expanduser().resolve(strict=True)
        if not p.is_dir() or p == Path(p.anchor) or p == ROOT or p in ROOT.parents or ROOT in p.parents:
            raise ValueError('Alohida hujjat papkasini tanlang. Disk ildizi va dastur papkasi mumkin emas.')
        write = input('Yangi hisobot yozishga ham ruxsat? HA / YO‘Q: ').strip() == 'HA'
        item = {'path': str(p), 'read': True, 'write': write}
        if confirm('Papka ruxsatini saqlash', item):
            settings['grants'] = [g for g in settings['grants'] if Path(g['path']).resolve() != p] + [item]
            (ROOT / 'permissions.json').write_text(json.dumps(settings, indent=2), encoding='utf-8')
        return
    if args.command == 'check':
        print('Papka ruxsatlari:', json.dumps(settings['grants'], ensure_ascii=False, indent=2))
        print('Ovoz namunasi:', (STATE / 'voice.npy').exists())
        print('API va mikrofon bu buyruqda tekshirilmaydi.')
        return
    if args.command == 'enroll':
        from .voice import Voice
        Voice(STATE).enroll()
        print('Ovoz namunasi faqat kompyuteringizda saqlandi.')
        return
    from dotenv import load_dotenv
    from openai import OpenAI
    from .agent import Agent
    from .files import FileTools
    load_dotenv(ROOT / '.env')
    if not os.getenv('OPENAI_API_KEY') or not os.getenv('OPENAI_MODEL'):
        raise ValueError('.env ichida OPENAI_API_KEY va OPENAI_MODEL kerak. Kalitni GitHub’ga yuklamang.')
    client = OpenAI(timeout=45, max_retries=1)
    agent = Agent(client, os.environ['OPENAI_MODEL'], FileTools(settings['grants'], confirm, ROOT))
    voice = None
    if args.command == 'voice':
        from .voice import Voice
        voice = Voice(STATE)
        if not voice.profile.exists():
            raise ValueError('Avval python -m jarvis enroll orqali ovozingizni yozing.')
        if not confirm('Ovoz va savollar OpenAI API’ga yuboriladi. Javob sun’iy ovozda o‘qiladi.', 'Davom etish'):
            return
    else:
        print('Matnli diagnostika rejimi: ovoz tekshirilmaydi. Savollar OpenAI API’ga yuboriladi.')
    print('Chiqish: /exit. Mikrofon faqat Enter bosilgandan keyin 8 soniya yozadi.')
    while True:
        try:
            command = input('\nEnter = gapirish: ' if voice else '\nSiz: ').strip()
            if command == '/exit':
                break
            if voice:
                audio = voice.record()
                accepted, score = voice.verify(audio, settings['speaker_threshold'])
                print(f'Ovoz o‘xshashligi: {score:.3f}; chegara: {settings["speaker_threshold"]}')
                if not accepted:
                    print('Ovoz mos kelmadi. So‘rov yuborilmadi.')
                    continue
                transcript = client.audio.transcriptions.create(
                    model=os.getenv('OPENAI_STT_MODEL', 'whisper-1'), file=voice.wav_file(audio), language='uz')
                command = transcript.text.strip()
                print('Siz:', command)
                if not command or not confirm('Gap to‘g‘ri tushunildimi?', command):
                    continue
            if not command:
                continue
            answer = agent.answer(command)
            print('\nJarvis:', answer)
            if voice:
                try:
                    response = client.audio.speech.create(model=os.getenv('OPENAI_TTS_MODEL', 'tts-1'),
                        voice='alloy', input=answer[:3500], response_format='wav')
                    voice.play(response.content)
                except Exception as exc:
                    print('Ovozli javob ishlamadi, matn yuqorida. Xato turi:', type(exc).__name__)
        except (KeyboardInterrupt, EOFError):
            break
        except Exception as exc:
            print('So‘rov bajarilmadi:', type(exc).__name__)
            print('API model/kalit/balans, internet va mikrofonni tekshiring. Qayta urinishingiz mumkin.')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, ImportError) as exc:
        print('Sozlash xatosi:', str(exc))
        raise SystemExit(1)
