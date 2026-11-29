// ElevenLabs for the reel's voice-over. The key comes from ../.env (ELEVENLABS_API_KEY) and is never printed.
//   node reel/voice.mjs voices                       list the premade voices this plan can use
//   node reel/voice.mjs tts <voiceId> <script.txt> <out.mp3>   one take, with character timestamps (<out>.json)
//   node reel/voice.mjs stt <audio>                   transcribe a take or the final mix (Scribe) to check every word
// Takes are cached by (text, voice, model, settings): an identical request is never sent twice.
import fs from 'fs';
import path from 'path';
import crypto from 'crypto';
import { fileURLToPath } from 'url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ENV = path.join(HERE, '..', '.env');
// load .env into the process before the SDK reads it (the SDK reads ELEVENLABS_API_KEY from process.env)
if (!process.env.ELEVENLABS_API_KEY && fs.existsSync(ENV)) {
  for (const line of fs.readFileSync(ENV, 'utf8').split(/\r?\n/)) {
    const m = line.match(/^\s*ELEVENLABS_API_KEY\s*=\s*"?([^"\r\n]*)"?\s*$/);
    if (m) process.env.ELEVENLABS_API_KEY = m[1];
  }
}
if (!process.env.ELEVENLABS_API_KEY) { console.error('ELEVENLABS_API_KEY is not set: run `npx -y @elevenlabs/cli@latest onboard init`'); process.exit(1); }
const { ElevenLabsClient } = await import('@elevenlabs/elevenlabs-js');
const client = new ElevenLabsClient();

const MODEL = 'eleven_v4';
const SETTINGS = { stability: 0.55, similarityBoost: 0.75 };
const [cmd, ...args] = process.argv.slice(2);

if (cmd === 'voices') {
  const r = await client.voices.getAll();
  for (const v of r.voices.filter(v => v.category === 'premade'))
    console.log(`${v.voiceId}  ${v.name}  ${JSON.stringify(v.labels || {})}`);
} else if (cmd === 'tts') {
  const [voiceId, scriptPath, out] = args;
  const text = fs.readFileSync(scriptPath, 'utf8').trim();
  const key = crypto.createHash('sha1').update(JSON.stringify([text, voiceId, MODEL, SETTINGS])).digest('hex').slice(0, 12);
  const cache = path.join(HERE, 'audio', 'vo', 'cache', `${key}.json`);
  fs.mkdirSync(path.dirname(cache), { recursive: true });
  let res;
  if (fs.existsSync(cache)) { res = JSON.parse(fs.readFileSync(cache, 'utf8')); console.log('cached take', key); }
  else {
    res = await client.textToSpeech.convertWithTimestamps(voiceId, { text, modelId: MODEL, voiceSettings: SETTINGS,
      outputFormat: 'mp3_44100_128', applyTextNormalization: 'on', languageCode: 'en' });
    fs.writeFileSync(cache, JSON.stringify(res));
    console.log('new take', key, `${text.length} characters`);
  }
  fs.mkdirSync(path.dirname(out), { recursive: true });
  fs.writeFileSync(out, Buffer.from(res.audioBase64 || res.audio_base64, 'base64'));
  fs.writeFileSync(out.replace(/\.\w+$/, '.json'), JSON.stringify({ text, voiceId, model: MODEL, alignment: res.alignment || res.normalizedAlignment }, null, 1));
  console.log('wrote', out);
} else if (cmd === 'stt') {
  const r = await client.speechToText.convert({ file: new Blob([fs.readFileSync(args[0])]), modelId: 'scribe_v1' });
  console.log(r.text);
} else if (cmd === 'music') {
  // node reel/voice.mjs music <prompt.txt> <seconds> <out.mp3>
  const [promptPath, secs, out] = args;
  const prompt = fs.readFileSync(promptPath, 'utf8').trim();
  const audio = await client.music.compose({ prompt, musicLengthMs: Math.round(+secs * 1000), modelId: 'music_v2_5', forceInstrumental: true });
  const chunks = [];
  for await (const c of audio) chunks.push(Buffer.from(c));
  fs.mkdirSync(path.dirname(out), { recursive: true });
  fs.writeFileSync(out, Buffer.concat(chunks));
  console.log('wrote', out);
} else {
  console.log('usage: voices | tts <voiceId> <script.txt> <out.mp3> | stt <audio> | music <prompt.txt> <seconds> <out.mp3>');
}
