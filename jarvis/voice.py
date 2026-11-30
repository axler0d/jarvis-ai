import io
import numpy as np
import sounddevice as sd
import soundfile as sf


class Voice:
    def __init__(self, state):
        from resemblyzer import VoiceEncoder
        self.encoder = VoiceEncoder(device='cpu')
        self.profile = state / 'voice.npy'

    def record(self, seconds=8):
        print(f'{seconds} soniya gapiring...')
        audio = sd.rec(int(seconds * 16000), samplerate=16000, channels=1, dtype='float32')
        sd.wait()
        return audio[:, 0]

    def embedding(self, audio):
        from resemblyzer import preprocess_wav
        wav = preprocess_wav(audio, source_sr=16000)
        if len(wav) < 16000 * 2:
            raise ValueError('Kamida 2 soniya aniq nutq kerak. Mikrofonni tekshiring.')
        result = self.encoder.embed_utterance(wav)
        if not np.isfinite(result).all():
            raise ValueError('Ovoz namunasi yaroqsiz.')
        return result / np.linalg.norm(result)

    def enroll(self):
        if self.profile.exists():
            raise ValueError('Ovoz allaqachon saqlangan. Qayta sozlash uchun state/voice.npy ni o‘zingiz o‘chiring.')
        embeddings = []
        for i in range(3):
            input(f'{i+1}/3: turli gaplarni 8 soniya ayting. Boshlash: Enter.')
            embeddings.append(self.embedding(self.record()))
        for a in embeddings:
            for b in embeddings:
                if float(np.dot(a, b)) < 0.65:
                    raise ValueError('Namunalar bir-biriga mos emas. Jim xonada qayta urinib ko‘ring.')
        reference = np.mean(embeddings, axis=0)
        np.save(self.profile, reference / np.linalg.norm(reference), allow_pickle=False)

    def verify(self, audio, threshold):
        reference = np.load(self.profile, allow_pickle=False)
        score = float(np.dot(reference, self.embedding(audio)))
        return score >= threshold, score

    @staticmethod
    def wav_file(audio):
        output = io.BytesIO()
        sf.write(output, audio, 16000, format='WAV', subtype='PCM_16')
        output.seek(0)
        output.name = 'command.wav'
        return output

    @staticmethod
    def play(raw):
        samples, rate = sf.read(io.BytesIO(raw), dtype='float32')
        sd.play(samples, rate)
        sd.wait()
