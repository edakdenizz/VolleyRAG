/* ════════════════════════════════════════════════════════════════
   chat.js  –  VolleyRAG Sohbet Motoru
   
   Strateji:
     1. Foundry Local'e (OpenAI-uyumlu API) bağlanmayı dene
     2. Bağlantı yoksa yerel RAG motoruyla yanıt üret (Demo Mod)
   
   RAG Süreci:
     retrieveChunks(query)  → top-K chunk seç
     buildPrompt(chunks)    → sistem + context + soru
     callModel(prompt)      → Foundry Local veya demo engine
   ════════════════════════════════════════════════════════════════ */

'use strict';

// ─────────────────────────────────────────────────────────────────
// DURUM
// ─────────────────────────────────────────────────────────────────
const chatState = {
  connected:    false,
  demoMode:     true,
  modelName:    'Demo Modu',
  history:      [],          // {role, content}[]
  questionCount: 0,
  totalTokens:  0,
  latencies:    [],
};

// ─────────────────────────────────────────────────────────────────
// RAG CORPUS  (tüm voleybol bilgisi aranabilir parçalara bölünmüş)
// ─────────────────────────────────────────────────────────────────
const CORPUS = buildCorpus();

function buildCorpus() {
  const chunks = [];

  // Her turnuva için chunk
  TOURNAMENTS.forEach(t => {
    const text = [
      `${t.year} ${t.title}`,
      `Şampiyon: ${t.champ}`,
      t.second  ? `İkinci: ${t.second}`  : '',
      t.third   ? `Üçüncü: ${t.third}`   : '',
      t.mvp     ? `MVP: ${t.mvp}`         : '',
      t.oh1     ? `En İyi Dış Smaçör: ${t.oh1}` : '',
      t.oh2     ? `En İyi Dış Smaçör 2: ${t.oh2}` : '',
      t.opp     ? `En İyi Karşı Smaçör: ${t.opp}` : '',
      t.setter  ? `En İyi Kurucu: ${t.setter}` : '',
      t.mb1     ? `En İyi Orta: ${t.mb1}` : '',
      t.mb2     ? `En İyi Orta 2: ${t.mb2}` : '',
      t.libero  ? `En İyi Libero: ${t.libero}` : '',
      t.notes   ? `Not: ${t.notes}` : '',
    ].filter(Boolean).join('. ');

    chunks.push({
      id:       `tournament_${t.id}`,
      title:    `${t.year} ${t.title}`,
      category: t.cat,
      year:     t.year,
      text,
      keywords: [
        t.champ, t.second, t.third,
        t.mvp, t.oh1, t.oh2, t.opp, t.setter, t.mb1, t.mb2, t.libero,
        String(t.year), t.cat, t.catKey, t.title,
      ].filter(Boolean).map(k => k.toLowerCase()),
    });
  });

  // Her maç için chunk
  MATCHES.forEach(m => {
    const winner = m.score[0] > m.score[2] ? m.teamA : m.teamB;
    const text = [
      `${m.year} ${m.tournament} ${m.round}: ${m.teamA} - ${m.teamB} ${m.score}`,
      `Kazanan: ${winner}`,
      `Hücum Yüzdesi: ${m.teamA} ${m.atkA}, ${m.teamB} ${m.atkB}`,
      `Blok: ${m.teamA} ${m.blkA}, ${m.teamB} ${m.blkB}`,
      `Servis Ace: ${m.teamA} ${m.aceA}, ${m.teamB} ${m.aceB}`,
      `Hata: ${m.teamA} ${m.errA}, ${m.teamB} ${m.errB}`,
      `Setler: ${m.sets.map((s,i) => `Set ${i+1}: ${s.a}-${s.b}`).join(', ')}`,
      m.notes ? `Not: ${m.notes}` : '',
    ].filter(Boolean).join('. ');

    chunks.push({
      id:       `match_${m.id}`,
      title:    `${m.year} ${m.tournament} ${m.round}: ${m.teamA} vs ${m.teamB}`,
      category: 'Maç',
      year:     m.year,
      text,
      keywords: [
        m.teamA, m.teamB, m.tournament, String(m.year),
        winner, 'final', m.round,
      ].map(k => k.toLowerCase()),
    });
  });

  // Her kadro için chunk
  Object.entries(ROSTERS).forEach(([teamName, r]) => {
    const playerList = r.players.map(p => `${p.name} (${p.pos}, ${p.ht}, ${p.club})`).join('; ');
    const text = [
      `${teamName} Milli Takımı ${r.year} Kadrosu`,
      `Turnuva: ${r.tournament}`,
      `Baş Antrenör: ${r.coach}`,
      `Oyuncular: ${playerList}`,
    ].join('. ');

    chunks.push({
      id:       `roster_${teamName}`,
      title:    `${teamName} Kadrosu (${r.year})`,
      category: 'Kadro',
      year:     parseInt(r.year),
      text,
      keywords: [
        teamName, r.coach,
        ...r.players.map(p => p.name.toLowerCase()),
        ...r.players.map(p => p.pos.toLowerCase()),
        r.year, r.tournament,
      ].map(k => String(k).toLowerCase()),
    });
  });

  return chunks;
}

// ─────────────────────────────────────────────────────────────────
// BM25-BENZERI RETRIEVAL (TF-IDF + keyword overlap)
// ─────────────────────────────────────────────────────────────────

function tokenize(text) {
  return text.toLowerCase()
    .replace(/[^a-z0-9çğışöüıa-ı\s]/gi, ' ')
    .split(/\s+/)
    .filter(t => t.length > 1);
}

function retrieveChunks(query, topK = 3) {
  const queryTokens = tokenize(query);

  const scored = CORPUS.map(chunk => {
    let score = 0;

    // 1. Keyword overlap (doğrudan eşleşme)
    queryTokens.forEach(qt => {
      if (chunk.keywords.some(kw => kw.includes(qt) || qt.includes(kw))) {
        score += 3;
      }
    });

    // 2. Full text overlap
    const chunkTokens = tokenize(chunk.text);
    const overlap = queryTokens.filter(qt =>
      chunkTokens.some(ct => ct.includes(qt) || qt.includes(ct))
    ).length;
    score += overlap;

    // 3. Yıl bonusu
    const yearMatch = query.match(/\b(201[4-9]|202[0-4])\b/);
    if (yearMatch && String(chunk.year) === yearMatch[1]) score += 5;

    // 4. Kategori bonusu
    const catHints = {
      vnl: ['vnl', 'milletler', 'nations league'],
      euro: ['eurovolley', 'avrupa', 'euro'],
      world: ['dünya', 'world'],
      olym: ['olimpiyat', 'olympic', 'olimpik'],
      match: ['final', 'maç', 'match', 'vs', 'karşı'],
      roster: ['kadro', 'oyuncu', 'roster', 'squad', 'oynuyor', 'pozisyon'],
    };
    Object.entries(catHints).forEach(([cat, hints]) => {
      if (hints.some(h => query.toLowerCase().includes(h))) {
        if (cat === 'roster' && chunk.category === 'Kadro') score += 4;
        else if (cat === 'match' && chunk.category === 'Maç') score += 4;
        else if (cat === 'vnl' && chunk.keywords.includes('vnl')) score += 3;
        else if (cat === 'euro' && chunk.keywords.includes('euro')) score += 3;
        else if (cat === 'world' && chunk.keywords.includes('dünya şampiyonası')) score += 3;
        else if (cat === 'olym' && chunk.keywords.includes('olimpiyat')) score += 3;
      }
    });

    return { chunk, score };
  });

  return scored
    .sort((a, b) => b.score - a.score)
    .slice(0, topK)
    .filter(s => s.score > 0)
    .map(s => ({ ...s.chunk, score: s.score }));
}

// ─────────────────────────────────────────────────────────────────
// SİSTEM PROMPT İNŞAATÇISI
// ─────────────────────────────────────────────────────────────────

function buildSystemPrompt(retrievedChunks) {
  const context = retrievedChunks
    .map((c, i) => `--- KAYNAK ${i + 1}: ${c.title} ---\n${c.text}`)
    .join('\n\n');

  return `Sen, uluslararası kadın voleybolunda uzmanlaşmış bir RAG (Retrieval-Augmented Generation) asistanısın.
Aşağıdaki kaynak belgelere dayanarak soruları cevapla. Sadece bu kaynaklardaki bilgileri kullan.
Emin olmadığın bilgiler için "Verilerimde bu bilgi yok" de.
Yanıtlarını Türkçe ver. Kısa, net ve güvenilir ol.

BAĞLAM KAYNAKLARI:
${context || 'Bu soru için ilgili kaynak bulunamadı.'}`;
}

// ─────────────────────────────────────────────────────────────────
// DEMO MOD: YEREL CEVAP MOTORU
// ─────────────────────────────────────────────────────────────────

function generateDemoAnswer(query, chunks) {
  if (!chunks.length) {
    return 'Üzgünüm, bu soruyla ilgili verilerimde bir bilgi bulamadım. Türkiye, İtalya, Sırbistan, Çin, Brezilya gibi önemli takımlar veya VNL, EuroVolley, Olimpiyat, Dünya Şampiyonası hakkında sorular sorabilirsiniz.';
  }

  const q = query.toLowerCase();
  const topChunk = chunks[0];

  // MVP soruları
  if (q.includes('mvp') || q.includes('en değerli')) {
    const mvpChunks = chunks.filter(c => c.text.includes('MVP:'));
    if (mvpChunks.length) {
      const answers = mvpChunks.map(c => {
        const match = c.text.match(/MVP: ([^.]+)/);
        return match ? `**${c.title.split(' ').slice(0,2).join(' ')}**: ${match[1].trim()}` : null;
      }).filter(Boolean);
      return `İstediğiniz dönemdeki MVP ödülleri:\n\n${answers.map(a => `• ${a}`).join('\n')}`;
    }
  }

  // Bošković özel sorgusu
  if (q.includes('bošković') || q.includes('boskovic')) {
    const mvpWins = TOURNAMENTS.filter(t => t.mvp && t.mvp.includes('Bošković'));
    const count = mvpWins.length;
    const years = mvpWins.map(t => `${t.year} (${t.cat})`).join(', ');
    return `**Tijana Bošković** — Sırbistan'ın efsanevi dış smaçörü:\n\n• **MVP Sayısı:** ${count} kez\n• **MVP Aldığı Turnuvalar:** ${years}\n\nBošković aynı zamanda birçok turnuvada En İyi Dış Smaçör ve En İyi Karşı Smaçör ödüllerini de almıştır. Kariyeri boyunca VNL, EuroVolley ve Dünya Şampiyonası'nda rakipsiz bir performans sergilemiştir.`;
  }

  // Şampiyon soruları
  if (q.includes('şampiyon') || q.includes('kazandı') || q.includes('birinci')) {
    const match = topChunk.text.match(/Şampiyon: ([^,\.]+)/);
    if (match) {
      const champ = match[1].trim();
      const mvpMatch = topChunk.text.match(/MVP: ([^.]+)/);
      let answer = `**${topChunk.title}**\n\n🥇 **Şampiyon:** ${champ}`;
      if (mvpMatch) answer += `\n⭐ **MVP:** ${mvpMatch[1].trim()}`;
      if (topChunk.text.includes('Not:')) {
        const noteMatch = topChunk.text.match(/Not: ([^.]+)/);
        if (noteMatch) answer += `\n\n💬 *${noteMatch[1].trim()}*`;
      }
      return answer;
    }
  }

  // Pozisyon soruları
  if (q.includes('pozisyon') || q.includes('mevki') || q.includes('oynuyor')) {
    for (const [teamName, roster] of Object.entries(ROSTERS)) {
      const player = roster.players.find(p =>
        p.name.split(' ').some(word => q.includes(word.toLowerCase()))
      );
      if (player) {
        return `**${player.name}** — ${teamName} Milli Takımı\n\n• **Pozisyon:** ${player.pos}\n• **Boy:** ${player.ht}\n• **Kulübü:** ${player.club}`;
      }
    }
  }

  // Kadro soruları
  if (q.includes('kadro') || q.includes('oyuncu') || q.includes('listele') || q.includes('takım')) {
    const rosterChunk = chunks.find(c => c.category === 'Kadro');
    if (rosterChunk) {
      const teamName = Object.keys(ROSTERS).find(k =>
        rosterChunk.title.includes(k)
      );
      if (teamName) {
        const r = ROSTERS[teamName];
        const byPos = {};
        r.players.forEach(p => {
          if (!byPos[p.pos]) byPos[p.pos] = [];
          byPos[p.pos].push(p.name);
        });
        let answer = `**${teamName} Milli Takımı** — ${r.year} ${r.tournament}\n*Antrenör: ${r.coach}*\n\n`;
        Object.entries(byPos).forEach(([pos, names]) => {
          answer += `**${pos}:** ${names.join(', ')}\n`;
        });
        return answer.trim();
      }
    }
  }

  // Final/maç soruları
  if (q.includes('final') || q.includes('maç') || q.includes('yendi') || q.includes('nasıl')) {
    const matchChunk = chunks.find(c => c.category === 'Maç');
    if (matchChunk) {
      const m = MATCHES.find(m =>
        matchChunk.id === `match_${m.id}`
      );
      if (m) {
        const winner = m.score[0] > m.score[2] ? m.teamA : m.teamB;
        const loser  = winner === m.teamA ? m.teamB : m.teamA;
        return `**${m.year} ${m.tournament} ${m.round}**\n\n🏆 **${winner}** ${m.score} ${loser}\n\n**Takım İstatistikleri:**\n• Hücum Yüzdesi: ${m.teamA} ${m.atkA} — ${m.teamB} ${m.atkB}\n• Blok: ${m.teamA} **${m.blkA}** — ${m.teamB} ${m.blkB}\n• Servis Ace: ${m.teamA} **${m.aceA}** — ${m.teamB} ${m.aceB}\n\n**Set Detayları:**\n${m.sets.map((s,i) => `• Set ${i+1}: ${m.teamA} ${s.a}–${s.b} ${m.teamB}`).join('\n')}\n\n${m.notes ? `💬 *${m.notes}*` : ''}`;
      }
    }
  }

  // Genel fallback: en iyi chunk'ı özetle
  return `**${topChunk.title}**\n\n${topChunk.text
    .split('. ')
    .slice(0, 5)
    .map(s => `• ${s}`)
    .join('\n')}`;
}

// ─────────────────────────────────────────────────────────────────
// FOUNDRY LOCAL API ÇAĞRISI
// ─────────────────────────────────────────────────────────────────

async function callFoundryLocal(userMessage, systemPrompt) {
  const url   = document.getElementById('foundry-url').value.trim();
  const model = document.getElementById('foundry-model').value.trim();
  const temp  = parseFloat(document.getElementById('temp-slider').value);
  const maxTok = parseInt(document.getElementById('maxtok-slider').value);

  const messages = [
    { role: 'system',    content: systemPrompt },
    ...chatState.history.slice(-6),              // son 3 konuşma (6 mesaj)
    { role: 'user',      content: userMessage },
  ];

  const resp = await fetch(`${url}/chat/completions`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ model, messages, temperature: temp, max_tokens: maxTok, stream: false }),
    signal: AbortSignal.timeout(30000),
  });

  if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
  const data = await resp.json();
  return {
    content: data.choices[0].message.content,
    tokens:  data.usage?.total_tokens || 0,
    model:   data.model || model,
  };
}

// ─────────────────────────────────────────────────────────────────
// ANA SOHBET FONKSİYONU
// ─────────────────────────────────────────────────────────────────

async function sendMessage(userText) {
  if (!userText.trim()) return;

  const topK = parseInt(document.getElementById('topk-slider').value);
  const t0   = performance.now();

  // Retrieval
  const chunks = retrieveChunks(userText, topK);
  showRetrievedChunks(chunks);

  // Kullanıcı mesajını ekle
  addMessage('user', userText);
  chatState.history.push({ role: 'user', content: userText });

  // Typing göstergesi
  const typingEl = addTypingIndicator();

  let content = '';
  let source   = 'demo';
  let tokens   = 0;

  try {
    if (chatState.connected && !chatState.demoMode) {
      const systemPrompt = buildSystemPrompt(chunks);
      const result = await callFoundryLocal(userText, systemPrompt);
      content = result.content;
      tokens  = result.tokens;
      source  = 'foundry';
    } else {
      // Demo modu: yapay gecikme
      await new Promise(r => setTimeout(r, 600 + Math.random() * 600));
      content = generateDemoAnswer(userText, chunks);
      tokens  = Math.round(content.length / 4);
    }
  } catch (err) {
    content = `⚠️ Foundry Local'e bağlanılamadı: *${err.message}*\n\nDemo moduna geçildi.`;
    source  = 'demo';
    setDemoMode();
  }

  // Typing'i kaldır, yanıtı ekle
  typingEl.remove();
  addMessage('assistant', content, source);
  chatState.history.push({ role: 'assistant', content });

  // İstatistik güncelle
  const latency = performance.now() - t0;
  chatState.questionCount++;
  chatState.totalTokens += tokens;
  chatState.latencies.push(latency);
  updateSessionStats(tokens);

  // Token sayacı
  document.getElementById('chat-token-count').textContent =
    `Son yanıt: ~${tokens} token · ${(latency / 1000).toFixed(1)}s`;
}

// ─────────────────────────────────────────────────────────────────
// DOM YARDIMCILARI
// ─────────────────────────────────────────────────────────────────

function addMessage(role, content, source = null) {
  const container = document.getElementById('chat-messages');

  // Professional ChatGPT-style Avatars
  let avatar = '';
  if (role === 'user') {
    avatar = `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>`;
  } else if (role === 'assistant') {
    // A professional AI/Volley hybrid icon
    avatar = `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2a10 10 0 1 0 10 10H12V2Z"></path><path d="M12 12 2.1 7.1"></path><path d="M12 12l8.9 4.9"></path></svg>`;
  } else {
    avatar = `⚙️`;
  }

  // Country Flags Mapping
  const flagMap = {
    'Türkiye': '🇹🇷', 'Sırbistan': '🇷🇸', 'İtalya': '🇮🇹', 
    'Brezilya': '🇧🇷', 'ABD': '🇺🇸', 'Çin': '🇨🇳', 
    'Japonya': '🇯🇵', 'Polonya': '🇵🇱'
  };
  
  let formattedContent = content;
  if (role === 'assistant') {
    // Append flags to known country names in the output
    Object.keys(flagMap).forEach(country => {
      const regex = new RegExp(`\\b${country}\\b`, 'g');
      formattedContent = formattedContent.replace(regex, `${country} ${flagMap[country]}`);
    });
  }

  const html = markdownToHtml(formattedContent);

  const sourceBadge = source
    ? `<div class="msg-source-badge ${source}">
        ${source === 'foundry' ? '🟢 Foundry Local' : '🟠 Demo Modu (Yerel)'}
       </div>`
    : '';

  const el = document.createElement('div');
  el.className = `msg ${role}`;
  el.innerHTML = `
    <div class="msg-avatar">${avatar}</div>
    <div class="msg-content">
      ${html}
      ${sourceBadge}
    </div>`;

  container.appendChild(el);
  container.scrollTop = container.scrollHeight;
  return el;
}

function addTypingIndicator() {
  const container = document.getElementById('chat-messages');
  const el = document.createElement('div');
  el.className = 'msg assistant typing-indicator';
  el.innerHTML = `
    <div class="msg-avatar">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2a10 10 0 1 0 10 10H12V2Z"></path><path d="M12 12 2.1 7.1"></path><path d="M12 12l8.9 4.9"></path></svg>
    </div>
    <div class="msg-content">
      <div class="typing-dot" style="display:inline-block; width:6px; height:6px; background:#888; border-radius:50%; margin-right:4px;"></div>
      <div class="typing-dot" style="display:inline-block; width:6px; height:6px; background:#888; border-radius:50%; margin-right:4px;"></div>
      <div class="typing-dot" style="display:inline-block; width:6px; height:6px; background:#888; border-radius:50%;"></div>
    </div>`;
  container.appendChild(el);
  container.scrollTop = container.scrollHeight;
  return el;
}

function markdownToHtml(text) {
  return text
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/^• (.+)$/gm, '<li>$1</li>')
    .replace(/(<li>.*<\/li>\n?)+/g, m => `<ul>${m}</ul>`)
    .replace(/^(#{1,3})\s+(.+)$/gm, (_, h, t) => `<strong>${t}</strong>`)
    .replace(/\n\n/g, '</p><p>')
    .replace(/\n/g, '<br>')
    .replace(/^(.+)$/, '<p>$1</p>');
}

function showRetrievedChunks(chunks) {
  const container = document.getElementById('retrieved-chunks');
  if (!chunks.length) {
    container.innerHTML = '<div class="no-chunks">İlgili kaynak bulunamadı</div>';
    return;
  }
  container.innerHTML = chunks.map(c => `
    <div class="chunk-card">
      <div style="display:flex;justify-content:space-between;align-items:center">
        <div class="chunk-card-title">${c.title}</div>
        <div class="chunk-card-score">Skor: ${c.score}</div>
      </div>
      <div class="chunk-card-preview">${c.text.slice(0, 120)}…</div>
    </div>`).join('');
}

function updateSessionStats(tokens) {
  document.getElementById('ss-questions').textContent = chatState.questionCount;
  document.getElementById('ss-tokens').textContent    = chatState.totalTokens + tokens;
  const avgLatency = chatState.latencies.reduce((a,b) => a+b, 0) / chatState.latencies.length;
  document.getElementById('ss-latency').textContent  = `${(avgLatency / 1000).toFixed(1)}s`;
}

// ─────────────────────────────────────────────────────────────────
// BAĞLANTI YÖNETİMİ
// ─────────────────────────────────────────────────────────────────

async function tryConnect() {
  const url   = document.getElementById('foundry-url').value.trim();
  const model = document.getElementById('foundry-model').value.trim();

  setStatus('checking', 'Bağlanıyor…');

  try {
    const resp = await fetch(`${url}/models`, {
      signal: AbortSignal.timeout(5000),
    });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);

    const data = await resp.json();
    const models = data.data?.map(m => m.id) || [model];

    chatState.connected = true;
    chatState.demoMode  = false;
    chatState.modelName = models[0] || model;

    setStatus('online', `Bağlandı · ${chatState.modelName}`);
    document.getElementById('chat-model-name').textContent = chatState.modelName;
    document.getElementById('chat-model-dot').className = 'chat-model-dot online';
    document.getElementById('chat-source-label').textContent = `Kaynak: Foundry Local — ${chatState.modelName}`;

    addMessage('system', `✅ Foundry Local'e bağlandı. Model: **${chatState.modelName}**`);
  } catch (err) {
    setDemoMode(err.message);
  }
}

function setDemoMode(reason = '') {
  chatState.connected = false;
  chatState.demoMode  = true;
  chatState.modelName = 'Demo Modu (Yerel RAG)';

  setStatus('demo', 'Demo Modu');
  document.getElementById('chat-model-name').textContent = 'Voleybol RAG — Demo Modu';
  document.getElementById('chat-model-dot').className = 'chat-model-dot demo';
  document.getElementById('chat-source-label').textContent = 'Kaynak: Yerel RAG Veritabanı (Foundry Local bağlı değil)';
}

function setStatus(state, text) {
  const dot  = document.querySelector('.connection-status .status-dot');
  const label = document.getElementById('status-text');
  dot.className  = `status-dot ${state}`;
  label.textContent = text;
}

// ─────────────────────────────────────────────────────────────────
// OLAY DİNLEYİCİLERİ
// ─────────────────────────────────────────────────────────────────

// Gönder butonu
document.getElementById('chat-send-btn').addEventListener('click', () => {
  const input = document.getElementById('chat-input');
  const text  = input.value.trim();
  if (!text) return;
  input.value = '';
  autoResize(input);
  document.getElementById('chat-send-btn').classList.add('loading');
  sendMessage(text).finally(() => {
    document.getElementById('chat-send-btn').classList.remove('loading');
  });
});

// Enter ile gönder
document.getElementById('chat-input').addEventListener('keydown', e => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    document.getElementById('chat-send-btn').click();
  }
});

// Otomatik textarea yüksekliği
function autoResize(el) {
  el.style.height = 'auto';
  el.style.height = Math.min(el.scrollHeight, 120) + 'px';
}
document.getElementById('chat-input').addEventListener('input', e => autoResize(e.target));

// Öneri chip'leri
document.getElementById('chat-suggestions').addEventListener('click', e => {
  const chip = e.target.closest('.chip');
  if (!chip) return;
  const q = chip.dataset.q;
  document.getElementById('chat-input').value = q;
  document.getElementById('chat-send-btn').click();
});

// Temizle
document.getElementById('btn-clear-chat').addEventListener('click', () => {
  document.getElementById('chat-messages').innerHTML = '';
  chatState.history      = [];
  chatState.questionCount = 0;
  chatState.totalTokens  = 0;
  chatState.latencies    = [];
  document.getElementById('ss-questions').textContent = '0';
  document.getElementById('ss-tokens').textContent    = '0';
  document.getElementById('ss-latency').textContent   = '—';
  document.getElementById('retrieved-chunks').innerHTML = '<div class="no-chunks">Henüz soru sorulmadı</div>';
  addWelcomeMessage();
});

// Bağlan butonu
document.getElementById('btn-connect').addEventListener('click', tryConnect);

// Slider değerleri
['temp','maxtok','topk'].forEach(id => {
  const slider = document.getElementById(`${id}-slider`);
  const val    = document.getElementById(`${id}-val`);
  slider.addEventListener('input', () => { val.textContent = slider.value; });
});

// ─────────────────────────────────────────────────────────────────
// BAŞLANGIÇ
// ─────────────────────────────────────────────────────────────────

function addWelcomeMessage() {
  addMessage('assistant',
    `Merhaba! Ben **VolleyRAG** — uluslararası kadın voleybolunda uzmanlaşmış bir yapay zeka asistanıyım. 🏐\n\n**Bana şunları sorabilirsiniz:**\n• VNL, EuroVolley, Olimpiyat, Dünya Şampiyonası sonuçları\n• Rüya Takım ve MVP ödülleri (2014-2024)\n• Final maç istatistikleri (hücum %, blok, ace)\n• Türkiye, İtalya, Sırbistan, Çin, Brezilya kadroları\n\nAşağıdan hazır bir soru seçebilir veya kendiniz yazabilirsiniz!`,
    null
  );
}

// Sayfa yüklenince başlat
addWelcomeMessage();
setDemoMode();

// Foundry Local'e otomatik bağlanmayı dene
setTimeout(tryConnect, 800);
