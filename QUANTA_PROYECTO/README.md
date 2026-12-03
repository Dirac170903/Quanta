# QUANTA Challenge — Simulador 3D + Torneo de física y astronomía

## Archivos

- **QUANTA_Standalone.html**: abre este HTML en un navegador para utilizar el simulador 3D y un torneo **local** con perfiles de usuario, PIN de 4 dígitos, contador diario, ranking del mismo navegador, puntaje acumulativo y 1.000 preguntas distintas. Guarda un **código de recuperación local** al registrarte y utiliza **Exportar mis datos** para crear un respaldo. El correo indicado se conserva en el navegador, **no puede utilizarse para enviar recuperaciones desde un archivo HTML**.
- **public/index.html**: versión para alojar con el servidor. No contiene las respuestas del banco de preguntas; estas quedan privadas en el servidor.
- **server.js**: servidor Node.js para cuentas compartidas entre equipos, sesiones, clasificación real, puntuación evaluada en el servidor, persistencia en disco, protección básica contra intentos repetidos y recuperación por correo mediante SMTP opcional.
- **data/questions.json**: banco de 1.000 enunciados diferentes con 4 alternativas distintas, respuesta, tema y explicación. Reemplaza 461 enunciados repetidos y numerosas opciones duplicadas detectadas en el archivo original.
- **build_bank.py** y **build_frontend.py**: scripts de reconstrucción; no son necesarios para ejecutar el proyecto. Para aplicar cambios en `public/app.js` reconstruye los HTML con `python3 build_frontend.py`.
- **sources/**: respaldos de los dos HTML originales aportados para este desarrollo.

## Modo 1 — Prueba inmediata sin instalación

Abre `QUANTA_Standalone.html` (recomendado con Chrome o Edge). Necesita internet para cargar las bibliotecas originales de Tailwind CSS, Three.js, KaTeX y las fuentes. La cuenta y el puntaje se almacenan en `localStorage`; por eso:

- Se conservan al abrir la misma copia del archivo en el mismo perfil del navegador, siempre que no se borren los datos de navegación. Algunos navegadores restringen `localStorage` en archivos `file://`; para obtener almacenamiento fiable, sirve el archivo desde un servidor HTTP local.
- No se sincronizan con otros dispositivos ni representan un ranking público.
- El PIN de cuatro dígitos tiene protección limitada: la persona que controla el mismo navegador/archivo de respaldo también puede modificar los datos locales.
- El correo no se envía a ninguna parte. Para restablecer un PIN local utiliza el código que se muestra después del registro y la pestaña **Recuperar**.
- **Exportar mis datos** genera un archivo JSON con el avance de tu cuenta. Este archivo contiene información privada, como tu correo, y debe mantenerse a resguardo.

## Modo 2 — Cuentas reales para varios participantes (servidor propio)

Requisitos: Node.js 20 o superior.

```bash
cd QUANTA_PROYECTO
npm install
cp .env.example .env
npm start
```

Abre `http://127.0.0.1:3000` y crea un perfil. Si usas Windows PowerShell, copia `.env.example` con `Copy-Item .env.example .env`.

Los participantes **no usan cuentas externas**: se registran con un nombre público, un PIN de cuatro dígitos y un correo privado de recuperación. Su puntaje y preguntas vistas se guardan en `private-data/accounts.json` del servidor; **no** en su navegador. La clasificación solo muestra nombre y puntaje. Cada respuesta se valida del lado del servidor, así como su tiempo y los tres intentos diarios.

### Recuperación por correo

En `.env`, configura `QUANTA_SMTP_HOST`, `QUANTA_SMTP_PORT`, `QUANTA_SMTP_USER`, `QUANTA_SMTP_PASS` y `QUANTA_SMTP_FROM`. Se necesita **algún** servidor o proveedor de envío SMTP, administrado por el organizador; no se le pide a los participantes vincular su cuenta Gmail/Google u otras identidades. Cuando el SMTP está activo, el servidor envía un código de seis dígitos que expira en diez minutos para cambiar el PIN.

**Sin SMTP no existe recuperación por correo**. El sistema mostrará un aviso explícito, en lugar de simular que envió un mensaje.

### Publicación

Para un torneo público se requiere un servidor o hosting con almacenamiento persistente, HTTPS, configuración SMTP, copias de seguridad de `private-data/` y controles de seguridad adicionales (protección ante abuso, limitación distribuida de solicitudes, políticas de privacidad, auditoría). Este código es un prototipo funcional para pilotaje y no pretende ser infraestructura anti-fraude definitiva. Una clave de cuatro dígitos es débil; considera agregar verificación por correo al registrarse si habrá premios reales.

## Reglas actuales

- 1.000 preguntas **únicas por enunciado** y con alternativas sin duplicados. Se reparten entre membranas, ondas, acústica, cuántica, óptica, mecánica, electricidad y astronomía.
- 10 preguntas por ronda; hasta 3 rondas por día por cuenta según el calendario de **America/Santiago**.
- 15 segundos por pregunta, 100 puntos por respuesta correcta y hasta 150 puntos adicionales por rapidez.
- La pregunta se considera utilizada **al iniciar la ronda**, aunque el usuario cierre la página. No vuelve a asignarse a ese perfil.
- El banco se agota después de 1.000 preguntas asignadas; **no se reinicia automáticamente**, pues eso implicaría volver a repetirlas. Para mantener el torneo después de agotado hay que publicar una nueva edición con un banco distinto.
- Cierre inicial heredado del HTML del torneo: **5 de diciembre de 2026 a las 23:59:59 (Chile)**. Cambia la constante `END` en `public/app.js` y reconstruye `public/index.html` o `QUANTA_Standalone.html`; en modo servidor actualiza además `QUANTA_TOURNAMENT_END`.

## Aspectos que se conservaron del HTML base

La membrana 3D de `QUANTAA.html` conserva sus selectores de modos (3,1), (2,2), (5,3), sliders de armónicos, amplitud y velocidad, cámara orbital, zoom, pausa, malla visible/oculta, coloración dinámica y ecuación KaTeX. También se amplió y corrigió la sección explicativa situada debajo de la visualización, expresando el propósito de la marca sin afirmar procesos de cálculo que no ocurren en el navegador.
