#!/usr/bin/env python3
"""Construye QUANTA_Standalone.html y public/index.html con simulación 3D de fondo en el torneo."""
from pathlib import Path
import json

ROOT = Path(__file__).parent
base = (ROOT / "sources" / "QUANTAA_original.html").read_text(encoding="utf8")

# Simulador original conservado en su totalidad: cámara, controles, ecuación y membrana animada.
base = base.replace(
    "<title>QUANTA — Serie 01: Modos Normales 3D</title>",
    "<title>QUANTA — Simulador 3D y Torneo Científico</title>",
)
base = base.replace("Reinstalar Cámara", "Restablecer cámara")
base = base.replace(
    '<main class="w-full max-w-7xl',
    '<main id="simSection" class="relative z-10 w-full max-w-7xl',
    1,
)
base = base.replace(
    '<section class="w-full max-w-7xl mx-auto px-4 py-8">',
    '<section id="educationalSection" class="relative z-10 w-full max-w-7xl mx-auto px-4 py-8">',
    1,
)
base = base.replace(
    "Cómo los fenómenos numéricos de ondas se convierten en indumentaria científica",
    "De la simulación física a diseños que puedes explorar y vestir",
)
base = base.replace(
    "Las soluciones están cuantizadas por números enteros pares o impares",
    "Cada patrón está determinado por dos números enteros positivos",
)
base = base.replace(
    "corresponden a zonas de <strong>interferencia destructiva</strong>. En el estampado de las prendas de QUANTA, estas líneas determinan la geometría de las poleras.",
    "son <strong>líneas nodales</strong>, donde el desplazamiento de ese modo es nulo. Sus trazos organizan la composición visual de cada diseño QUANTA.",
)
base = base.replace(
    "Las crestas y valles representan la <strong>interferencia constructiva</strong>. La transición entre tonos cálidos y fríos refleja visualmente los gradientes de la solución calculada rigurosamente en Python.",
    "La altura y los colores representan el <strong>desplazamiento instantáneo</strong> de la membrana. La visualización se calcula en tiempo real a partir de la solución analítica de la ecuación de ondas.",
)
base = base.replace(
    "Divulgación Tangencial a través del Diseño Textil",
    "Ciencia, diseño e interacción",
)
base = base.replace("<span>-Máx (Cresta)</span>", "<span>−Máx</span>").replace(
    "<span>+Máx (Valle)</span>", "<span>+Máx</span>"
)
base = base.replace(
    "Serie 01 — Physical Wear & Normal Modes",
    "Serie 01 · Física aplicada al diseño",
)

# Capa de fondo 3D a pantalla completa para cuando se pasa al Torneo QUANTA
bg_layer = """
  <!-- FONDO 3D PERSISTENTE PARA EL TORNEO -->
  <div id="bgSimLayer" class="hidden fixed inset-0 z-0 pointer-events-none overflow-hidden">
    <div id="bgSimCanvasMount" class="w-full h-full"></div>
    <div class="absolute inset-0 bg-slate-950/55 backdrop-blur-[1px]"></div>
  </div>
"""
base = base.replace(
    "  <!-- TOP BAR / HEADER -->",
    bg_layer + "\n  <!-- TOP BAR / HEADER -->",
    1,
)

# Navegación con botón de Torneo QUANTA mucho más llamativo
nav = """
    <nav class="flex flex-wrap items-center gap-2.5" aria-label="Navegación QUANTA">
      <div class="flex items-center gap-1.5 rounded-xl border border-slate-700/70 bg-slate-950/85 p-1">
        <button id="tabSimBtn" class="px-3 py-2 rounded-lg font-mono text-xs font-semibold bg-gradient-to-r from-orange-500 via-purple-600 to-cyan-500 text-white transition">Simulador 3D</button>
        <button id="tabQuizBtn" class="group relative px-3.5 py-2 rounded-lg font-mono text-xs font-bold text-white bg-gradient-to-r from-orange-500/25 via-purple-600/30 to-cyan-500/25 border border-orange-400/75 shadow-[0_0_20px_rgba(249,115,22,0.4)] hover:shadow-[0_0_26px_rgba(6,182,212,0.6)] hover:scale-[1.03] transition-all flex items-center gap-2">
          <span class="text-sm leading-none" aria-hidden="true">🏆</span>
          <span>Torneo QUANTA</span>
          <span class="px-1.5 py-0.5 text-[9px] uppercase tracking-wider rounded-full bg-gradient-to-r from-orange-500 to-pink-500 text-white font-extrabold animate-pulse">Jugar</span>
        </button>
      </div>
      <button id="accountButton" class="text-xs font-mono px-3 py-2 rounded-xl border border-cyan-500/30 bg-cyan-950/30 text-cyan-200 hover:bg-cyan-900/40">Crear cuenta / Iniciar sesión</button>
      <button id="logoutButton" class="hidden text-xs text-slate-400 px-2 py-2 rounded-lg hover:text-white" title="Cerrar sesión">Salir</button>
    </nav>
"""
base = base.replace("  </header>", nav + "  </header>", 1)

# UX sobre propósito de marca
brand = """
      <div class="rounded-2xl bg-gradient-to-r from-orange-500/10 via-purple-500/10 to-cyan-500/10 border border-purple-500/20 p-5 sm:p-6">
        <p class="font-mono uppercase tracking-[.2em] text-xs font-semibold text-cyan-400 mb-2">Propósito de QUANTA</p>
        <h3 class="text-xl sm:text-2xl font-bold text-slate-50 leading-snug mb-3">La ciencia no solo se estudia: también se explora, se comparte y se viste.</h3>
        <p class="text-sm text-slate-300 leading-relaxed max-w-4xl">QUANTA transforma fenómenos de la física en experiencias visuales y piezas de indumentaria con identidad científica. Partimos de modelos matemáticos reales —como los modos normales de una membrana— para convertir sus estructuras, simetrías y patrones de vibración en propuestas de diseño. Nuestro objetivo es acercar el pensamiento científico a más personas mediante tres caminos complementarios: <strong class="text-white">simulación interactiva, aprendizaje lúdico y expresión textil</strong>.</p>
        <p class="text-xs text-slate-400 leading-relaxed mt-3">Experimenta con los armónicos, observa cómo cambia la superficie y participa en el torneo para poner a prueba tus conocimientos. Cada interacción conecta una idea física con una experiencia concreta.</p>
      </div>
"""
needle = """      <div class="grid grid-cols-1 md:grid-cols-3 gap-6 text-sm text-slate-300">"""
base = base.replace(needle, brand + "\n" + needle, 1)

# Optimización de color buffer
base = base.replace(
    """    const colors = new Float32Array(vertexCount * 3);\n""",
    """    const colors = new Float32Array(vertexCount * 3);\n    geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));\n""",
)
base = base.replace(
    "      geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));\n      geometry.computeVertexNormals();",
    "      geometry.attributes.color.needsUpdate = true;\n      geometry.computeVertexNormals();",
)

# API para alternar el render 3D entre el panel del simulador y el fondo del torneo
sim_bg_hook = """
    // --- TRANSFERENCIA DEL SIMULADOR AL FONDO DEL TORNEO ---
    window.quantaSim = {
      isBackground: false,
      setBackgroundMode(active) {
        this.isBackground = Boolean(active);
        const bgLayer = document.getElementById('bgSimLayer');
        const bgMount = document.getElementById('bgSimCanvasMount');
        const simContainer = document.getElementById('canvasContainer');
        if (!bgLayer || !bgMount || !simContainer) return;

        if (this.isBackground) {
          bgLayer.classList.remove('hidden');
          if (renderer.domElement.parentElement !== bgMount) {
            bgMount.appendChild(renderer.domElement);
          }
          camera.aspect = window.innerWidth / window.innerHeight;
          camera.updateProjectionMatrix();
          renderer.setSize(window.innerWidth, window.innerHeight);
        } else {
          bgLayer.classList.add('hidden');
          if (renderer.domElement.parentElement !== simContainer) {
            simContainer.appendChild(renderer.domElement);
          }
          const width = simContainer.clientWidth || window.innerWidth;
          const height = simContainer.clientHeight || 480;
          camera.aspect = width / height;
          camera.updateProjectionMatrix();
          renderer.setSize(width, height);
        }
      }
    };
"""
base = base.replace(
    "    // Window Resize Handler",
    sim_bg_hook + "\n    // Window Resize Handler",
    1,
)
base = base.replace(
    """    window.addEventListener('resize', () => {
      const width = container.clientWidth;
      const height = container.clientHeight;
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
      renderer.setSize(width, height);
    });""",
    """    window.addEventListener('resize', () => {
      const isBg = window.quantaSim && window.quantaSim.isBackground;
      const width = isBg ? window.innerWidth : container.clientWidth;
      const height = isBg ? window.innerHeight : container.clientHeight;
      if (width > 0 && height > 0) {
        camera.aspect = width / height;
        camera.updateProjectionMatrix();
        renderer.setSize(width, height);
      }
    });""",
)

# Sección Torneo QUANTA: z-10 sobre el fondo 3D, sin contadores visibles del banco de preguntas
quiz = """
  <!-- TORNEO / Progreso por cuenta — con simulación 3D activa de fondo -->
  <main id="quizSection" class="hidden relative z-10 w-full max-w-7xl mx-auto px-4 py-7 flex-1 flex flex-col gap-6">
    <!-- Nodos ocultos de compatibilidad para evitar errores si app.js los actualiza -->
    <span id="seenCount" class="hidden" aria-hidden="true"></span>
    <span id="remainingCount" class="hidden" aria-hidden="true"></span>
    <div id="seenBar" class="hidden" aria-hidden="true"></div>

    <div class="glass-panel rounded-2xl overflow-hidden border border-purple-500/30 shadow-2xl">
      <div class="h-1 bg-gradient-to-r from-orange-500 via-purple-600 to-cyan-400"></div>
      <div class="p-6 sm:p-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
        <div>
          <p class="font-mono text-[11px] uppercase tracking-[.22em] font-bold text-orange-400">Divulgación · Desafío · Comunidad</p>
          <h2 class="font-mono font-black text-2xl sm:text-3xl text-white mt-2">QUANTA CHALLENGE <span class="text-cyan-400">2026</span></h2>
          <p class="text-sm text-slate-300 mt-3 max-w-2xl leading-relaxed">Una competencia diaria de divulgación científica, descubrimientos y actualidad en física y astronomía. Cada ronda presenta 10 preguntas aleatorias con 15 segundos por respuesta y bonificación por rapidez.</p>
          <p class="text-xs text-slate-400 mt-2">3 intentos por día · Puntaje acumulativo · Preguntas aleatorias sin repetir · Sin acceso con Google ni redes sociales</p>
        </div>
        <div class="bg-slate-950/80 border border-slate-700 rounded-xl py-3 px-5 text-center shrink-0">
          <p class="text-[10px] uppercase font-mono text-slate-400">Cierre 05/12/2026 · Chile</p>
          <div id="countdown" class="text-lg mt-1 font-mono font-bold text-cyan-300 whitespace-nowrap">Calculando...</div>
        </div>
      </div>
    </div>
    <div id="systemNotice" class="hidden p-4 bg-orange-500/15 border border-orange-500/40 text-orange-300 rounded-xl text-sm"></div>
    <div class="flex items-center gap-2 flex-wrap justify-between">
      <span id="modeBadge" class="font-mono text-[11px] text-slate-300 bg-slate-950/60 px-3 py-1.5 rounded-lg border border-slate-800">Detectando almacenamiento...</span>
      <div class="flex items-center gap-2">
        <button id="btnBackup" class="hidden text-xs font-mono bg-slate-950/75 border border-slate-700 px-3 py-2 rounded-lg text-cyan-300 hover:bg-slate-800">Exportar mis datos</button>
        <label for="backupImport" class="cursor-pointer text-xs font-mono bg-slate-950/75 border border-slate-700 px-3 py-2 rounded-lg text-slate-300 hover:bg-slate-800">Importar respaldo local</label>
        <input id="backupImport" type="file" accept="application/json,.json" class="hidden">
      </div>
    </div>
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-5">
      <section class="lg:col-span-8 flex flex-col gap-5">
        <div id="quizGate" class="glass-panel p-8 rounded-2xl text-center border border-slate-800 shadow-xl">
          <div class="text-4xl mb-3">ℏ</div>
          <h3 class="text-xl font-bold text-white mb-2">Tu desafío empieza aquí</h3>
          <p class="text-sm text-slate-300 max-w-lg mx-auto leading-relaxed mb-5">Crea una cuenta con un nombre y PIN de cuatro dígitos. Usaremos el correo únicamente para recuperación cuando el torneo funcione en un servidor con envío de correo.</p>
          <button id="btnOpenAuth" class="py-3 px-6 rounded-xl font-semibold font-mono text-sm text-white bg-gradient-to-r from-orange-500 via-purple-600 to-cyan-500 shadow-lg hover:brightness-110 transition">Crear mi cuenta QUANTA</button>
        </div>
        <div id="quizLogged" class="hidden flex flex-col gap-4">
          <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div class="glass-panel p-4 rounded-xl"><p class="text-xs text-slate-400 mb-1">Puntaje total</p><strong id="totalScore" class="text-xl font-mono text-cyan-300">0</strong></div>
            <div class="glass-panel p-4 rounded-xl"><p class="text-xs text-slate-400 mb-1">Mejor ronda</p><strong id="bestScore" class="text-xl font-mono text-orange-300">0</strong></div>
            <div class="glass-panel p-4 rounded-xl"><p class="text-xs text-slate-400 mb-1">Intentos hoy</p><strong id="attemptCount" class="text-xl font-mono text-purple-300">0/3</strong></div>
          </div>
          <div class="glass-panel p-5 sm:p-7 rounded-2xl relative min-h-[285px] shadow-xl">
            <div id="startPanel" class="text-center flex flex-col gap-4 items-center justify-center min-h-[215px]">
              <div class="text-[11px] font-mono tracking-widest uppercase text-cyan-400">Perfil activo: <span id="playerName">—</span></div>
              <h3 class="text-2xl text-white font-bold">¿Preparado para competir?</h3>
              <p id="startNote" class="text-sm text-slate-300 max-w-lg">Cada ronda selecciona 10 preguntas aleatorias inéditas para tu cuenta.</p>
              <button id="startButton" class="px-6 py-3 rounded-xl font-mono text-xs sm:text-sm font-bold text-white bg-gradient-to-r from-orange-500 via-purple-600 to-cyan-500 hover:brightness-110 disabled:opacity-40 shadow-lg">Comenzar ronda de 10 preguntas</button>
            </div>
            <div id="questionPanel" class="hidden flex flex-col gap-4">
              <div class="flex justify-between items-center pb-3 border-b border-slate-700 font-mono text-xs">
                <span class="text-slate-400">Pregunta <span id="qCount" class="text-white">1/10</span></span>
                <span class="text-cyan-300">Ronda: <span id="currentScore">0</span> pts</span>
              </div>
              <div class="flex flex-wrap justify-between items-center gap-3">
                <span id="qTopic" class="text-xs uppercase tracking-wider font-mono text-purple-400">Divulgación</span>
                <span id="timerBadge" class="text-sm text-cyan-300 font-mono font-bold bg-slate-950/80 px-3 py-2 rounded-lg border border-slate-700">15.0 s</span>
              </div>
              <h3 id="questionText" class="text-lg font-semibold leading-relaxed text-white">Cargando pregunta...</h3>
              <div id="optionsContainer" class="grid gap-2"></div>
              <div id="feedbackBox" class="hidden rounded-xl bg-slate-950/90 border border-slate-700 p-4"><p id="feedbackLabel" class="text-sm text-cyan-300 font-semibold"></p><p id="feedbackReason" class="text-xs text-slate-300 mt-1.5 leading-relaxed"></p></div>
            </div>
            <div id="roundResult" class="hidden min-h-[215px] flex flex-col justify-center items-center text-center gap-4">
              <p class="font-mono uppercase tracking-widest text-xs text-cyan-400">Ronda finalizada</p>
              <h3 id="resultScore" class="text-3xl font-mono font-bold text-white">0 puntos</h3>
              <p id="resultDetails" class="text-sm text-slate-300 max-w-lg"></p>
              <p class="text-xs text-slate-400">Total acumulado: <strong id="resultTotal" class="text-cyan-300">0</strong> pts</p>
              <div class="flex items-center gap-3 flex-wrap justify-center"><button id="nextRoundButton" class="px-5 py-3 rounded-xl bg-gradient-to-r from-orange-500 to-purple-600 text-sm font-bold text-white disabled:opacity-40">Nueva ronda</button><button id="resultCloseButton" class="text-xs text-slate-300 border border-slate-700 rounded-xl px-5 py-3">Ver progreso</button></div>
            </div>
          </div>
        </div>
        <p id="toast" class="text-xs text-cyan-300 min-h-5"></p>
      </section>
      <aside class="lg:col-span-4 flex flex-col gap-5">
        <div class="glass-panel p-5 rounded-2xl shadow-xl">
          <div class="flex items-center justify-between mb-3"><h3 class="text-sm font-bold text-white uppercase font-mono">Ranking QUANTA</h3><span class="text-[11px] text-orange-400 font-mono">Top 10</span></div>
          <p class="text-xs text-slate-400 leading-relaxed mb-4">Clasificación por puntos acumulados. Aquí solo se muestra el nombre elegido.</p>
          <div id="rankingList" class="flex flex-col gap-2"></div>
        </div>
        <div class="glass-panel p-5 rounded-2xl shadow-xl">
          <h3 class="font-semibold text-white text-sm mb-2">¿Cómo funciona el desafío?</h3>
          <p class="text-xs text-slate-300 leading-relaxed">Cada acierto vale <strong class="text-white">100 puntos + hasta 150 de bonificación</strong> según la rapidez. Una respuesta incorrecta o fuera de tiempo no suma puntos. Las preguntas se asignan de forma aleatoria en cada ronda sin repetirse dentro de tu cuenta.</p>
          <p id="dataPrivacy" class="text-xs text-cyan-300/80 border-t border-slate-800 mt-3 pt-3 leading-relaxed"></p>
        </div>
      </aside>
    </div>
  </main>
"""
base = base.replace(
    "  </main>\n\n  <!-- EDUCATIONAL SECTION",
    "  </main>\n\n" + quiz + "\n  <!-- EDUCATIONAL SECTION",
    1,
)

modal = """
  <!-- ACCESO PROPIO — sin proveedores OAuth -->
  <div id="authModal" class="hidden fixed inset-0 z-[90] bg-slate-950/85 backdrop-blur-md flex justify-center items-center p-4 overflow-y-auto">
    <div role="dialog" aria-modal="true" aria-label="Cuenta QUANTA" class="w-full max-w-md glass-panel rounded-2xl p-6 sm:p-7 border border-purple-500/35 shadow-2xl my-auto">
      <div class="flex justify-between items-start mb-4"><div><p class="text-xs font-mono text-cyan-400 uppercase tracking-widest">Cuenta QUANTA</p><h2 class="text-2xl font-bold text-white mt-1">Tu puntaje, tu identidad</h2></div><button id="closeAuth" aria-label="Cerrar" class="text-slate-400 text-2xl hover:text-white">×</button></div>
      <p class="text-xs text-slate-400 mb-4 leading-relaxed">Solo se necesita un nombre, una clave numérica y un correo para recuperar el acceso cuando esté habilitado el servidor de correo. Nunca solicitamos iniciar sesión con Google, Facebook ni otras cuentas.</p>
      <div class="flex gap-1 rounded-lg bg-slate-950/70 p-1 mb-5">
        <button data-auth-tab="login" class="px-3 py-2 rounded-lg text-xs font-mono bg-purple-600 text-white">Ingresar</button>
        <button data-auth-tab="register" class="px-3 py-2 rounded-lg text-xs font-mono text-slate-300">Registrarme</button>
        <button data-auth-tab="recover" class="px-3 py-2 rounded-lg text-xs font-mono text-slate-300">Recuperar</button>
      </div>
      <form id="form-login" class="flex flex-col gap-3">
        <label class="text-xs text-slate-300">Nombre de usuario<input id="loginName" class="quanta-input" autocomplete="username" required minlength="3" maxlength="24" placeholder="Tu nombre QUANTA"></label>
        <label class="text-xs text-slate-300">PIN de cuatro cifras<input id="loginPin" class="quanta-input" type="password" inputmode="numeric" pattern="[0-9]{4}" maxlength="4" autocomplete="current-password" required placeholder="••••"></label>
        <button class="quanta-primary" type="submit">Entrar a mi cuenta</button>
      </form>
      <form id="form-register" class="hidden flex flex-col gap-3">
        <label class="text-xs text-slate-300">Nombre público (3–24 caracteres)<input id="registerName" class="quanta-input" autocomplete="nickname" maxlength="24" minlength="3" required placeholder="El nombre que aparecerá en el ranking"></label>
        <label class="text-xs text-slate-300">PIN de cuatro cifras<input id="registerPin" class="quanta-input" type="password" inputmode="numeric" pattern="[0-9]{4}" maxlength="4" autocomplete="new-password" required placeholder="••••"></label>
        <label class="text-xs text-slate-300">Correo de recuperación (no es público)<input id="registerEmail" class="quanta-input" type="email" autocomplete="email" required placeholder="correo@ejemplo.cl"></label>
        <button class="quanta-primary" type="submit">Crear cuenta privada</button>
      </form>
      <form id="form-recover" class="hidden flex flex-col gap-3">
        <p id="recoveryHint" class="text-xs leading-relaxed text-slate-400"></p>
        <label class="text-xs text-slate-300">Nombre de usuario<input id="recoverName" class="quanta-input" required placeholder="Tu nombre QUANTA"></label>
        <label class="text-xs text-slate-300">Correo registrado<input id="recoverEmail" class="quanta-input" type="email" placeholder="correo@ejemplo.cl"></label>
        <button id="btnRecoveryRequest" class="border border-purple-500/40 rounded-lg text-xs py-2.5 text-purple-200 hover:bg-purple-900/25" type="button">Enviar código al correo (modo servidor)</button>
        <label class="text-xs text-slate-300">Código recibido o código de respaldo local<input id="recoverCode" class="quanta-input" required placeholder="Código de recuperación"></label>
        <label class="text-xs text-slate-300">Nuevo PIN de cuatro cifras<input id="recoverNewPin" class="quanta-input" type="password" inputmode="numeric" pattern="[0-9]{4}" maxlength="4" required placeholder="••••"></label>
        <button class="quanta-primary" type="submit">Restablecer clave</button>
      </form>
      <div id="offlineRecoveryCode" class="hidden mt-4 p-4 border border-amber-500/40 bg-amber-500/10 rounded-xl">
        <p class="text-xs text-amber-300 font-bold mb-2">Guarda este código. Solo se mostrará una vez.</p>
        <div id="recoveryCode" class="text-lg text-white font-mono tracking-wider break-all"></div>
        <p class="text-xs text-slate-400 mt-2">Si olvidas tu PIN en esta versión local, el correo NO podrá recuperarlo. Este código permite cambiarlo en el mismo navegador o desde un respaldo.</p>
        <div class="flex gap-2 mt-3"><button id="btnCopyRecovery" type="button" class="text-xs border border-amber-500/40 px-3 py-2 rounded-lg text-amber-200">Copiar código</button><button id="btnRecoveryDone" type="button" class="text-xs bg-purple-600 px-3 py-2 rounded-lg text-white">Ya lo guardé</button></div>
      </div>
      <p id="authError" class="text-xs min-h-5 text-orange-400 mt-4" role="status"></p>
      <p class="text-[11px] text-slate-500 leading-relaxed mt-3">Una clave de 4 dígitos es cómoda, pero no ofrece protección fuerte por sí sola. No guardes información sensible en el perfil.</p>
    </div>
  </div>
"""
base = base.replace("  <!-- FOOTER -->", modal + "\n  <!-- FOOTER -->", 1)
base = base.replace(
    '<footer class="w-full',
    '<footer class="relative z-10 w-full',
    1,
)

style = """
    .hidden { display:none !important; }
    .quanta-input { display:block; width:100%; margin-top:7px; padding:12px 13px; background:rgba(2,6,23,.85);border:1px solid #334155; border-radius:9px;color:#f1f5f9;outline:none;font-size:14px; }
    .quanta-input:focus { border-color:#22d3ee;box-shadow:0 0 0 2px rgba(6,182,212,.15); }
    .quanta-primary {width:100%; margin-top:6px; padding:12px 15px; background:linear-gradient(100deg,#f97316,#9333ea,#06b6d4);border-radius:10px;color:white;font-weight:700;font-size:13px;}
    button:disabled { cursor:not-allowed; opacity:.55; }
    @media (prefers-reduced-motion:reduce) { * {scroll-behavior:auto!important;transition:none!important;animation:none!important} }
"""
base = base.replace("  </style>", style + "  </style>", 1)

# Sincronizador automático de fondo 3D y estilos de pestaña (independiente de app.js)
sync_script = """
<script>
(function () {
  function syncQuantaView() {
    const quizSection = document.getElementById('quizSection');
    const eduSection = document.getElementById('educationalSection');
    const tabSimBtn = document.getElementById('tabSimBtn');
    const tabQuizBtn = document.getElementById('tabQuizBtn');
    if (!quizSection) return;

    const isQuiz = !quizSection.classList.contains('hidden');
    if (eduSection) {
      eduSection.classList.toggle('hidden', isQuiz);
    }
    if (tabSimBtn && tabQuizBtn) {
      if (isQuiz) {
        tabSimBtn.className = 'px-3 py-2 rounded-lg font-mono text-xs font-semibold text-slate-400 hover:text-white transition';
        tabQuizBtn.className = 'px-3.5 py-2 rounded-lg font-mono text-xs font-bold text-white bg-gradient-to-r from-orange-500 via-purple-600 to-cyan-500 shadow-[0_0_24px_rgba(168,85,247,0.55)] transition-all flex items-center gap-2';
      } else {
        tabSimBtn.className = 'px-3 py-2 rounded-lg font-mono text-xs font-semibold bg-gradient-to-r from-orange-500 via-purple-600 to-cyan-500 text-white transition';
        tabQuizBtn.className = 'group relative px-3.5 py-2 rounded-lg font-mono text-xs font-bold text-white bg-gradient-to-r from-orange-500/25 via-purple-600/30 to-cyan-500/25 border border-orange-400/75 shadow-[0_0_20px_rgba(249,115,22,0.4)] hover:shadow-[0_0_26px_rgba(6,182,212,0.6)] hover:scale-[1.03] transition-all flex items-center gap-2';
      }
    }
    if (window.quantaSim && typeof window.quantaSim.setBackgroundMode === 'function') {
      window.quantaSim.setBackgroundMode(isQuiz);
    }
  }

  window.addEventListener('DOMContentLoaded', () => {
    const quizSection = document.getElementById('quizSection');
    if (quizSection) {
      const observer = new MutationObserver(syncQuantaView);
      observer.observe(quizSection, { attributes: true, attributeFilter: ['class'] });
    }
    syncQuantaView();
  });
})();
</script>
"""

app = (ROOT / "public" / "app.js").read_text(encoding="utf8")
localbank = json.loads((ROOT / "data" / "questions.json").read_text(encoding="utf8"))

for name, bank in [("QUANTA_Standalone.html", localbank), ("index.html", [])]:
    code = base
    script = (
        "
<script>window.QUANTA_LOCAL_BANK = "
        + json.dumps(bank, ensure_ascii=False, separators=(",", ":")).replace("</", "<\/")
        + ";</script>
<script>
"
        + app
        + "
</script>
"
        + sync_script
    )
    code = code.replace("</body>", script + "</body>")
    destination = (ROOT / name) if name == "QUANTA_Standalone.html" else (ROOT / "public" / name)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(code, encoding="utf8")
    print(destination, "bytes", len(code))
