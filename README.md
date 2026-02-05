# DSPy-Based Prompt Optimization

Ky projekt implementon një sistem të automatizuar për optimizimin e prompt-eve duke përdorur framework-un **DSPy**, me arkitekturë të ndarë **frontend–backend** dhe mekanizëm **human-in-the-loop** për përmirësim gradual të përgjigjeve të gjeneruara nga modele gjuhësore të mëdha (LLM).

Projekti është realizuar në kuadër të një punimi diplome dhe ka për qëllim demonstrimin praktik të prompt engineering si proces i strukturuar dhe i automatizuar, pa ndërhyrje në peshat e modelit gjuhësor.

---

## Teknologjitë e përdorura

- Python
- DSPy
- FastAPI
- OpenAI API
- React
- Vite

---

## Arkitektura e sistemit

Sistemi është ndërtuar sipas arkitekturës **klient–server**:

- **Frontend** (React/Vite) shërben si shtresë prezantuese për ndërveprim me përdoruesin.
- **Backend** (FastAPI + DSPy) përmban të gjithë logjikën e inteligjencës artificiale, optimizimit të prompt-eve dhe menaxhimit të feedback-ut.

E gjithë logjika e AI-së është e centralizuar në backend, ndërsa frontend-i nuk përmban inteligjencë artificiale.

---

## Instalimi i varësive

### Backend

Varësitë e backend-it instalohen përmes skedarit `requirements.txt`, i cili përmban të gjitha libraritë e nevojshme për ekzekutimin e sistemit. Rekomandohet përdorimi i Python **3.10** ose më të ri.

```bash
pip install -r requirements.txt
```

Para ekzekutimit të backend-it, duhet të konfigurohet skedari `.env` me çelësin e OpenAI API-së:

```env
OPENAI_API_KEY=your_api_key_here
```

Për arsye sigurie, në depozitor është përfshirë vetëm skedari `.env.example`, ndërsa `.env` përdoret vetëm lokalisht.

---

### Frontend

Varësitë e frontend-it instalohen përmes menaxherit të paketave `npm`.

```bash
npm install
```

---

## Ekzekutimi lokal i sistemit

### Nisja e backend-it (FastAPI + DSPy)

```bash
uvicorn main:app --reload
```

Backend-i ekzekutohet në:
```
http://127.0.0.1:8000
```

---

### Nisja e frontend-it (React/Vite)

```bash
npm run dev
```

Frontend-i ekzekutohet në:
```
http://localhost:5173
```

---

## Përdorimi i sistemit

1. Hap frontend-in në shfletuesin e internetit.
2. Parashtron një pyetje në gjuhë natyrore.
3. Zgjedh nivelin e detajimit të përgjigjes.
4. Sistemi gjeneron përgjigjen përmes pipeline-it DSPy.
5. Përdoruesi mund të japë feedback mbi cilësinë e përgjigjes.

---

## Human-in-the-Loop Feedback

Sistemi mbështet feedback nga përdoruesi për vlerësimin e cilësisë së përgjigjeve të gjeneruara. Ky feedback përdoret për zgjerimin e train set-it dhe përmirësimin gradual të sjelljes së sistemit përmes optimizimit automatik të prompt-eve, pa ri-trajnim të modelit gjuhësor.

Ky mekanizëm mundëson ndërtimin e një sistemi **AI adaptive**, të drejtuar nga ndërveprimi njerëzor.

---

## Statusi i projektit

Projekt akademik – Punim diplome  
Përdoret për qëllime edukative dhe demonstruese.
