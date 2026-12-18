<div align="center">

<img src="image/logopage03.png" alt="Logotipo de Baize" width="320" />

# 白泽 Baize Agent

**Decir todo lo que se sabe, guardar cada secreto**

<p align="center">
  <a href="https://atomgit.com/Com_Xu/Baize">
    <img src="https://atomgit.com/Com_Xu/Baize/star/new_badge.svg" alt="AtomGit">
  </a>
  &nbsp;&nbsp;
  <a href="https://trendshift.io/repositories/233391?utm_source=trendshift-badge&amp;utm_medium=badge&amp;utm_campaign=badge-trendshift-233391" target="_blank" rel="noopener noreferrer">
    <img src="https://trendshift.io/api/badge/trendshift/repositories/233391/daily?language=JavaScript" alt="Xu123-Bob%2FBaize | Trendshift" width="250" height="55"/>
  </a>
  &nbsp;&nbsp;
  <a href="https://get.microsoft.com/installer/download/9PMVVH25R7XN?referrer=appbadge" target="_self" >
	  <img src="https://get.microsoft.com/images/en-us%20dark.svg" width="200"/>
  </a>
</p>

<p align="center">
  <a href="https://github.com/Xu123-Bob/Baize/stargazers">
    <img src="https://img.shields.io/github/stars/Xu123-Bob/Baize?style=flat-square&logo=github" alt="GitHub stars">
  </a>
  <a href="https://github.com/Xu123-Bob/Baize/forks">
    <img src="https://img.shields.io/github/forks/Xu123-Bob/Baize?style=flat-square&logo=github" alt="GitHub forks">
  </a>
  <a href="https://github.com/Xu123-Bob/Baize/blob/main/LICENSE">
    <img src="https://img.shields.io/github/license/Xu123-Bob/Baize?style=flat-square" alt="License">
  </a>
  <a href="https://github.com/Xu123-Bob/Baize/releases">
    <img src="https://img.shields.io/github/v/release/Xu123-Bob/Baize?style=flat-square&logo=github&label=Release&include_prereleases" alt="GitHub release">
  </a>
  <a href="https://www.python.org/downloads/">
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  </a>
  <a href="image/抖音.png">
    <img src="https://img.shields.io/badge/Douyin-Escanea%20para%20seguir-FE2C55?style=flat-square&logo=douyin&logoColor=white" alt="Douyin">
  </a>
</p>

<p align="center">
  <a href="README.cn.md">简体中文</a> |
  <a href="README.en.md">English</a> |
  <a href="README.ja.md">日本語</a> |
  <a href="README.ko.md">한국어</a> |
  <a href="README.es.md">Español</a> |
  <a href="README.fr.md">Français</a> |
  <a href="README.ru.md">Русский</a>
</p>

</div>

----------

Un asistente de seguridad para VibeCoding inspirado en una criatura mítica china.

**Un Coding Agent de código abierto con sólidas capacidades de protección de la privacidad y auditoría de proyectos, compatible con múltiples backends (DeepSeek / compatible con OpenAI / Zhipu / Tongyi / Kimi / Ollama local), y con capacidades completas como llamadas a herramientas, carga de habilidades, delegación a subagentes, compresión de contexto, sandbox seguro e interacción multilingüe.**

**El producto de escritorio ya está disponible en Microsoft Store.**

----------

# Protección de privacidad en el dispositivo
- **Protección de privacidad bidireccional reversible**：la información sensible se sustituye por marcadores antes de enviarse al LLM y se restaura automáticamente tras la respuesta. Es transparente para el usuario: el historial, los parámetros de herramientas y la respuesta final permanecen en texto original, mientras que el LLM solo ve marcadores aleatorios no adivinables como `«PZ_PHONE_a3f8b2c1d4e5f6a7»`.
- **Redacción completa en disco**：los archivos de sesión, transcripciones comprimidas y registros de auditoría se redactan automáticamente antes de escribirse (activado por defecto). No queda PII en texto plano en el disco.
- **Resistencia a inyección**：los marcadores usan tokens aleatorios criptográficos de 64 bits, no enumerables, no falsificables y no reutilizables; los marcadores antiguos se invalidan inmediatamente al cambiar de sesión.
- **Varias formas de activar la protección**：mediante lenguaje natural en la línea de comandos o con el comando más preciso `/privacy`.
- **Agente local**：sin base de datos remota, ejecución totalmente local y sin recopilar información del usuario.

# Capacidades de auditoría de proyectos
- **Seguimiento de trazas de Function Calling**: La versión de escritorio de Baize Agent muestra la traza de ejecución de Function Calling durante la ejecución de herramientas, para que los desarrolladores puedan comprender, aprender y seguir el proceso.
- **Auditoría automática de código y tareas de desarrollo**: Localiza y explica con precisión todos los `class`, `def`, la lógica de funciones, la configuración del entorno y otros contenidos en la generación y modificación de código. *Ayuda a los desarrolladores en la revisión de proyectos, la asignación de responsabilidades y el mantenimiento posterior*.
- **Dos formatos de presentación de informes de auditoría**: Los resultados finales de la auditoría se almacenan en el directorio de trabajo de la tarea en formatos `.docx` y `.md`.
- **Dos formas de activación**: Una vez finalizadas las tareas de código y desarrollo, se llama automáticamente a `review.py` para auditar el código. También se puede ejecutar manualmente mediante el comando `/review`.
- **Seguimiento de trazas de comportamiento del Agent**: Las sesiones de terminal generan `.baize_session`, que contiene las trazas de sesión del Agent y archivos de registro. Las trazas de sesión del Agent en formato JSON de la versión de escritorio se almacenan en la carpeta `.baize_desktop_sessions`.

# Características
- **Soporte de múltiples backends**：DeepSeek, cualquier API compatible con OpenAI (GLM / Qwen / Kimi / OpenAI) y Ollama local, cambio con un clic.
- **Inicio sin configuración**：genera archivos de configuración en el primer arranque; el usuario solo introduce la clave una vez.
- **Redacción de privacidad**：identifica y redacta automáticamente **30+ tipos** de información sensible antes de enviarla al LLM (teléfonos, correos, documentos de identidad, pasaportes, tarjetas bancarias, números internacionales, API Key, JWT, cadenas de conexión a BD, direcciones MAC, etc.) y restaura tras la respuesta; **también se redacta al escribir en disco**, sin dejar texto plano. Modos estándar / estricto, activables por lenguaje natural o `/privacy`.
- **Interacción multilingüe**：chino / inglés / japonés / coreano / español / francés / alemán / ruso / árabe. Di `English` o `/lang ja`, y la IA piensa y responde en ese idioma.
- **Cadena de herramientas completa**：ejecución bash, lectura/escritura/edición de archivos, búsqueda glob/grep, búsqueda y obtención web, tareas en segundo plano, gestión de tareas y todo.
- **Sistema de habilidades (Skills)**：carga conocimiento de dominio (SKILL.md) bajo demanda para que la IA sea más profesional en escenarios concretos.
- **Subagentes (Subagents)**：delega tareas complejas a subagentes con contexto independiente para evitar contaminar la sesión principal.
- **Hooks**：hooks en Python o Shell, interceptación antes/después de llamadas a herramientas, registros de auditoría, formateo automático y control por pruebas.
- **Protocolo MCP**：conecta servidores de herramientas externos (GitHub, Filesystem, etc.) mediante Model Context Protocol.
- **Compresión de contexto**：compresión en dos niveles (truncado de resultados de herramientas + resumen LLM), compatible con conversaciones muy largas.
- **Sandbox seguro**：lista blanca de comandos, detección de escape de rutas, bloqueo de comandos peligrosos, protección de archivos sensibles, interceptación de inyección de scripts.
- **Terminal con tema negro-dorado**：ancho CJK adaptable, resaltado de sintaxis, coloreado de diffs, plegado de pensamientos.
- **Versión de escritorio descargable**：Baize Agent Desktop está disponible en Microsoft Store.
- **Auditoría de proyectos de desarrollo de código**: Al finalizar un proyecto de desarrollo de código, se genera automáticamente un informe de auditoría del proyecto para ayudar a los desarrolladores en el mantenimiento posterior, la asignación de responsabilidades y la revisión del proyecto.

# Presentación del producto
Sitio estático: https://baize-agent-website.pages.dev/

# Guía de instalación, configuración y extensión
<a href="Baize-Installation-Configuration-and-Extension-Guide.es.md">Guía de instalación, configuración y extensión</a>

# Interfaz de usuario interactiva
<div align="center">
Pantalla de inicio de la versión de escritorio de Baize--01
</div>

<p align="center">
  <img src="image/clipage11.png" alt="Pantalla de inicio de la versión de escritorio de Baize" width="800" />
</p>

<div align="center">
Pantalla de inicio de la versión de escritorio de Baize--02
</div>

<p align="center">
  <img src="image/clipage12.png" alt="Pantalla de inicio de la versión de escritorio de Baize" width="800" />
</p>

<div align="center">
Interfaz de ejecución de la versión de escritorio de Baize--01
</div>

<p align="center">
  <img src="image/clipage08.jpg" alt="Interfaz de ejecución de la versión de escritorio de Baize" width="800" />
</p>

<div align="center">
Interfaz de inicio del terminal Baize
</div>

<p align="center">
  <img src="image/clipage01.jpg" alt="Interfaz de inicio del terminal Baize" width="800" />
</p>


# Rastreo de trazas de llamadas a funciones
<div align="center">
Rastreo de trazas de llamadas a funciones--01
</div>

<p align="center">
  <img src="image/clipage07.jpg" alt="Rastreo de trazas de llamadas a funciones" width="800" />
</p>

# Interacción multilingüe (terminal)
Baize admite **nueve idiomas**：中文, English, 日本語, 한국어, Español, Français, deutsch, русский, العربية.

Hay dos formas de cambiar:

## Método 1: hablar directamente (detección automática)
Baize detecta automáticamente el idioma de entrada y cambia:
```
>>> 降旨：Hello, help me write a Python script
[系统] 已检测到输入语言为 English，白泽已切换为 English 交互。
（白泽用英文回复）

>>> 降旨：日本語で答えてください
[系统] 已检测到输入语言为 日本語，白泽已切换为 日本語 交互。
（白泽用日文回复）
```

## Método 2: comando manual
```
>>> 降旨：/lang                # 查看当前语言和可用列表
[系统] 当前语言：中文 (zh)
[系统] 可用语言：
    zh    中文 ←
    en    English
    ja    日本語
    ko    한국어
    es    Español
    fr    Français

>>> 降旨：/lang English        # 用语言名切换
>>> 降旨：/lang ja             # 用语言代码切换
>>> 降旨：/lang 西班牙语        # 中文名也可以
```
Admite **nombre del idioma / código de idioma / nombre chino / nombre nativo**. Por ejemplo, para cambiar a inglés sirve cualquiera de `English`, `en`, `英语`, `英文`.

# Diseño de seguridad (núcleo)
Baize activa por defecto los siguientes mecanismos:
- **Lista blanca de comandos**：solo se permiten comandos comunes como ls, cat, grep, git, python3.
- **Detección de escape de rutas**：todas las operaciones de archivos se limitan al directorio de trabajo actual y /tmp.
- **Bloqueo de comandos peligrosos**：bloquea rm -rf /, fork bomb, curl | sh, git push --force, etc.
- **Protección de archivos sensibles**：prohíbe modificar .env, .ssh/, id_rsa, *.pem, etc.
- **Interceptación de inyección de scripts**：detecta bypass como python -c "os.system(...)".
- **Límites de recursos de procesos**：limita CPU, memoria y número de procesos en Linux/macOS.
- **Redacción de privacidad (bidireccional reversible)**：PII sustituida por marcadores aleatorios en salida y restaurada en entrada; escritura en disco redactada de forma independiente.
- **Resistencia a inyección de marcadores**：token aleatorio criptográfico de 64 bits + neutralización en entrada + aislamiento de sesión.
- **Redacción de registros de auditoría**：`hook_audit_log` se redacta antes de escribir + truncado + se rechaza la escritura si falla.
Si necesitas relajar restricciones en proyectos de confianza, modifica ALLOWED_COMMANDS y FORBIDDEN_PATH_PATTERNS en Baize.py.

# Redacción de privacidad (núcleo)
Baize incorpora protección **bidireccional reversible + redacción en disco** que cubre todo el recorrido desde la entrada hasta el disco:
- **Salida**：antes de enviar al LLM, las PII se sustituyen por marcadores no adivinables.
- **Entrada**：los marcadores en las respuestas del LLM se restauran al texto original.
- **Disco**：los archivos de sesión, transcripciones comprimidas y registros de auditoría se **redactan de forma independiente** antes de escribir; no queda texto plano.
**Desactivado por defecto**; actívalo cuando sea necesario.

## Dos formas de activarlo
### Método 1: lenguaje natural
```
>>>降旨：开启隐私脱敏
[系统] 隐私脱敏已开启（标准模式）。

>>>降旨：开启严格脱敏
[系统] 隐私脱敏已开启（严格模式）。

>>>降旨：关闭隐私保护
[系统] 隐私脱敏已关闭。
```

### Método 2: comandos con barra
- `/privacy on` activar modo estándar
- `/privacy strict` activar modo estricto
- `/privacy off` desactivar
- `/privacy status` ver estado, ID de sesión, número de reglas, estadísticas LRU/TTL
- `/privacy rules` listar todas las reglas (incluido estado de activación)
- `/privacy rule-off <name>` desactivar una regla
- `/privacy rule-on  <name>` reactivar una regla
- `/privacy test <text>` probar la redacción
- `/privacy clear` vaciar mapeos de marcadores y **rotar el ID de sesión**

## Dos modos
**Estándar**：números móviles de China continental, documentos de identidad, tarjetas bancarias (validación Luhn), correos, IPv4/IPv6, API Key de OpenAI/Anthropic/GitHub/AWS, Bearer Token, bloques de clave privada, campos de contraseña, credenciales en URL.

**Estricto**：todas las reglas estándar + nombres chinos, números QQ, ID de WeChat, matrículas de China continental.

## Funcionamiento
```
Entrada del usuario (con PII real) → messages guardan texto original

    ↓  sanitize_messages()

Al LLM se le envía [[PHONE_1]], [[EMAIL_1]]

    ↓  respuesta del LLM

Marcadores devueltos → restore_message()
```
Se restauran al texto original → escritura en disco / visualización / ejecución de herramientas.
- **Redacción de privacidad (bidireccional reversible)**：PII sustituida por marcadores aleatorios en salida y restaurada en entrada; escritura en disco redactada de forma independiente.
- **Resistencia a inyección de marcadores**：token aleatorio criptográfico de 64 bits + neutralización en entrada + aislamiento de sesión.
- **Redacción de registros de auditoría**：`hook_audit_log` se redacta antes de escribir + truncado + se rechaza la escritura si falla.

## Clasificación inteligente de parámetros de herramientas
**Redactados** (parámetros de texto puro, no usados para ejecución real):
- `todo`, `ask_user_question`, `task_create`, `task_update`

**No redactados** (rutas/comandos/URL se usan realmente):
- `run_read` / `run_write` / `run_edit` / `run_glob` / `run_grep` (rutas usadas para IO)
- `run_bash` / `background_run` (comandos ejecutados)
- `run_webfetch` / `web_search` (URL realmente enviadas a la red)
- `set_workspace` (ruta usada para `chdir`)
- `load_skills` (nombres de habilidades enumerados)
- `agent` (contexto del subagente redactado de forma independiente)
- `mcp_*` (semántica desconocida, tratamiento conservador)

**Todo se redacta al escribir en disco** (el contenido en disco no se reejecuta; prioridad a la seguridad).

## Redacción al escribir en disco
**Activada por defecto**, independiente de la redacción en memoria. Incluso con `/privacy off` (sin redacción en memoria), la escritura en disco aplica al menos las reglas estándar.

**Características clave**：
- La redacción en disco usa una **tabla de mapeo independiente y de un solo uso** — los marcadores en disco **no se pueden restaurar**, porque la tabla se descarta.
- Si falla la redacción en disco, **se rechaza escribir texto plano** (sin degradación ni omisión silenciosa).
- Si archivos de sesión antiguos contienen texto plano, se redactan y reescriben automáticamente al guardar por primera vez.

**Cómo desactivar** (no recomendado)：cambiar `PERSIST_REDACT_ENABLED = False` en `Baize.py`.

## Ejemplos
```
>>>降旨：/privacy test 我的手机号 13812345678，邮箱 a@b.com
原文：我的手机号 13812345678，邮箱 a@b.com
脱敏：我的手机号 [[PHONE_1]]，邮箱 [[EMAIL_1]]
还原：我的手机号 13812345678，邮箱 a@b.com

>>>降旨：/privacy status
[隐私脱敏]
当前模式 : 标准模式 (standard)
会话 ID : 7d2f5e91
启用规则数 : 34 / 41
活跃占位符 : 2
映射容量 : 2 / 2000
TTL : 86400 秒
LRU 淘汰 : 0
TTL 淘汰 : 0
脱敏调用次数: 3
还原调用次数: 3

>>>降旨：/privacy rules
[隐私脱敏规则清单] 共 41 条
【标准+严格】
[✓] phone_cn 中国大陆手机号 (standard,strict)
[✓] id_card_cn 中国大陆身份证号 (standard,strict)
[✓] jwt JWT Token (standard,strict)
...
【仅严格】
[✓] name_cn 中文姓名 (strict)
[✓] address_cn 中文详细地址 (strict)
...
用法：
/privacy rule-off <name> 禁用某条规则
/privacy rule-on <name> 重新启用
```

### Ejemplos de prueba
<div align="center">
Activar y configurar las funciones de privacidad en la versión de escritorio -- 01
</div>

<p align="center">
  <img src="image/privary04.png" alt="Activar y configurar las funciones de privacidad en la versión de escritorio" width="800" />
</p>

<div align="center">
Activar y configurar las funciones de privacidad en la versión de escritorio -- 02
</div>

<p align="center">
  <img src="image/privary05.png" alt="Activar y configurar las funciones de privacidad en la versión de escritorio" width="800" />
</p>

<div align="center">
Pruebas de protección de la privacidad en el terminal
</div>

<p align="center">
  <img src="image/privary06.jpg" alt="Pruebas de protección de la privacidad en el terminal" width="800" />
</p>

# ❓ Preguntas frecuentes
- **P：No sé usar el terminal.**
**R：Descarga la versión de escritorio desde Microsoft Store. Busca Baize Agent e instálalo.**

- P：¿Dónde se introduce la clave?
R：`~/.baize/.env`, no el `.env` de la raíz del proyecto.

- P：¿Hay que reinstalar al cambiar de backend?
R：No. Cambia `active_provider` en `~/.baize/config.toml`.

- P：¿Ollama local necesita clave?
R：No. Selecciona `active_provider = "ollama"` y deja `env_key` vacío.

- P：¿Cómo cambio el directorio de trabajo?
R：En la conversación di "switch to /path/to/project"; Baize llamará a la herramienta `set_workspace`.

- P：¿Qué pasa si el contexto es demasiado largo?
R：Baize comprime automáticamente en dos niveles: primero trunca resultados antiguos de herramientas y luego pide al LLM un resumen. También puedes ejecutar `/compact` manualmente.

- P：¿Eliminará mis archivos por error?
R：La lista blanca de comandos bloquea por defecto operaciones peligrosas como `rm -rf /`; antes de escribir archivos se muestra un diff y se solicita confirmación.

- P：¿Cómo conecto Baize a SPSS?
R：1. Instala `pip install -r requirements-data.txt`; 2. Define `SPSS_INSTALL_PATH` al directorio de instalación de SPSS; 3. Activa el servidor spss en `MCP/mcp_config.json`. Ver la sección "Acceso a datos (SPSS / SQL)".

- P：¿Qué hago si aparece `SPSS batch: NOT FOUND`?
R：Significa que no se encontró el motor SPSS. Comprueba que `SPSS_INSTALL_PATH` apunte al directorio que contiene `stats.exe`; si solo procesas archivos `.sav`, puedes ignorar este aviso (se degrada a modo archivo).

- P：¿Qué software extra hace falta para conectar bases SQL?
R：Instala `atengk-mcp-server-rdbms` en la capa Python (`pip install` lo hace automáticamente). **Los usuarios de SQL Server también necesitan Microsoft ODBC Driver 18 a nivel de sistema**, que no se puede instalar con pip.

- P：¿Baize puede borrar por error los datos de mi base de datos?
R：No. SQL MCP solo permite SELECT por defecto y bloquea todas las escrituras a nivel de AST. Aun así, se recomienda encarecidamente crear una **cuenta de base de datos de solo lectura** para Baize como doble protección.

- P：¿Los datos de los resultados de SPSS se filtran al LLM?
R：Si la redacción de privacidad está activada (`/privacy on`), los resultados de herramientas se redactan automáticamente (teléfonos, correos, documentos de identidad y otras PII) antes de enviarse al LLM. **Pero se recomienda usar también una cuenta de BD de solo lectura + muestreo de datos** (consultar solo los campos necesarios) para reducir el riesgo.

- P：¿Por qué Baize va más lento y usa más tokens tras añadir SPSS/SQL?
R：Porque las definiciones de herramientas expuestas por los servidores MCP se envían al LLM en cada ronda. SPSS tiene 60+ herramientas, lo que añade unos 6000–12000 tokens de sobrecoste fijo. Si tus flujos habituales no usan SPSS, pon `enabled` en `false` y actívalo cuando lo necesites.

<pre>
██████╗  █████╗ ██╗███████╗███████╗
██████║ ██╔══██╗██║╚══███╔╝██╔════╝
██╔══██╗███████║██║  ███╔╝ █████╗  
██╔══██║██╔══██║██║ ███╔╝  ██╔══╝  
██████╔╝██║  ██║██║███████╗███████╗
██████╔╝██║  ██║██║███████╗███████║
╚═════╝ ╚═╝  ╚═╝╚═╝╚══════╝╚══════╝
╚═════╝ ╚═╝  ╚═╝╚═╝╚══════╝╚══════╝
</pre>

# 🤝 Contribución
Se aceptan Issues y PR. Lee CONTRIBUTOR.md antes de enviar un PR.

**Thank you for every Contributor to Submit PR**
- Github Contributor：
[@wangyipeng0724](https://github.com/wangyipeng0724)

[![Contributors](https://contrib.rocks/image?repo=Xu123-Bob/Baize&v=2)](https://github.com/Xu123-Bob/Baize/graphs/contributors)

# Licencia
MIT License

# Agradecimientos
- Este proyecto está alojado en AtomGit en China: https://atomgit.com/Com_Xu/Baize
- Gracias a AtomGit por incluir este proyecto en el programa de incubación G-star.
- Gracias a los contribuidores de PR, seguidores de Douyin y estudiantes que me siguen.
- Inspirado por excelentes herramientas AI Coding como Claude Code y Codex.
- Construido sobre DeepSeek, OpenAI SDK y MCP.
- Gracias a todos los desarrolladores que recorren el camino del Vibe Coding.

# ☕ Patrocinio
Si Baize te resulta útil, se agradece el patrocinio. El desarrollo independiente lleva mucho tiempo. El patrocinio no cambiará el calendario de actualizaciones del producto. ¡Gracias por tu apoyo!
<p align="center">
  <img src="image/support.jpg" alt="Código QR de WeChat" width="200" />
</p>

# Contacto
- **Si te interesa Baize o quieres participar en cooperación open source, puedes contactarme por los siguientes medios.**
- **Actualmente estoy abierto a oportunidades laborales. Si mis capacidades encajan con tus necesidades, espero trabajar contigo.**

<p align="center">
  <img src="image/weixin.jpg" alt="Código QR de WeChat" width="200" />
</p>

<p align="center">Escanea el código QR de WeChat e indica cooperación open source de Baize o reclutamiento empresarial</p>

<p align="center">
  <img src="image/抖音.png" alt="Código QR de Douyin" width="200" />
</p>

<p align="center">Escanea el código QR de Douyin para seguir</p>

