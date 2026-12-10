# دليل استوديو الفيديو والموشن جرافيك الشامل — نسخة نصية

> **الأصل:** `library/studio-reference.pdf` (٤ صفحات، ملف أرسله اسلام).
> **النسخة دي:** نقل نصي للدليل عشان يبقى مقروء ويدور عليه في GitHub. الـ PDF هو المرجع لو حصل فرق.
> **تحذير مهم:** الدليل بيوصف جهاز ويندوز بتاع حد تاني (كارت RTX 4060، مسارات `D:\` و `C:\Users\Hassa`). المسارات دي **مش بتاعتنا** ومكتوبة هنا كمرجع بس، **وممنوع** تتحط في أي سكربت أو إعداد في الريبو. الأفكار بس هي اللي بتتنقل.

---

## العنوان

**LOCAL VIDEO & MOTION STUDIO · 2026 REFERENCE GUIDE**

الدليل الشامل لأدوات ومهارات استوديو الفيديو والموشن جرافيك

مرجع كامل لكل المحركات البرمجية، نماذج الذكاء الاصطناعي المحلية على RTX 4060، حزم التأثيرات، والـ 190 Skill المثبتة في بيئة العمل.

| 100% | 244 + 790 | +10 | 190 |
|---|---|---|---|
| تشغيل محلي بدون Higgsfield | مكون Remocn & PixelFX | محركات فيديو و3D وصوت | Skill متخصصة مثبتة |

---

## ١. مسارات المشروع والملفات المنتجة فعليًا

> المسارات دي على جهاز صاحب الدليل، مش عندنا. للعلم فقط.

| العنصر | المسار الفعلي على الجهاز | الوصف |
|---|---|---|
| مجلد الاستوديو الرئيسي | `D:\My Work\video-studio` | بيئة Remotion + Three.js + Motion Canvas + HyperFrames + SFX |
| بيئة الذكاء الاصطناعي (GPU) | `D:\My Work\video-studio\.venv-ai` | PyTorch 2.6.0+cu124 على كارت NVIDIA RTX 4060 (8GB VRAM) |
| مجلد الـ Skills العالمي | `C:\Users\Hassa\.gemini\config\skills\` | 190 مهارة تعمل تلقائيًا في كل المشاريع |
| الفيديو الشامل (كل المحركات) | `out\master-everything.mp4` | 28.5 ثانية · 1920×1080 · 30fps · H.264 + AAC (14.37 MB) |
| فيديو الستايلات المتعددة | `out\multi-style-reel.mp4` | 20.5 ثانية · Hook + Text-Behind-Person + Paper + Glitch |
| فيديو الزجاج والـ 3D | `out\studio-showcase-v2.mp4` | 22 ثانية · Frosted Glass iOS + Three.js + Habibi-TTS |

---

## ٢. المحركات الأساسية وبرامج الإنتاج المثبتة

| المحرك / الأداة | الإصدار / الحزمة | الاستخدام والإمكانات العملية |
|---|---|---|
| Remotion | 4.0.548 | بناء الفيديوهات والريلز بـ React/TypeScript مع حزم motion-blur، transitions، effects، noise، shapes، paths، three، lottie، google-fonts، captions |
| Blender | 5.3.0 | تصميم ومشاهد ثلاثية الأبعاد كاملة بالكود (BLENDER_EEVEE)، حركة الكاميرا، الإضاءة الواقعية، والخامات المعدنية والزجاجية |
| HyperFrames + GSAP | 0.10.15 / 3.12.7 | تحويل صفحات HTML/CSS/SVG + جداول GSAP مباشرة إلى فيديو MP4/WebM فائق الدقة عبر CLI (`hyperframes render`) |
| Three.js + R3F + Shaders | 5.0.1 / 0.172.0 | مشاهد WebGL تفاعلية، إضاءة استوديو RoomEnvironment، خامات MeshPhysicalMaterial، Postprocessing، وشيدر GLSL مخصصة |
| Motion Canvas | 3.17.2 | حزم `@motion-canvas/core` و `@motion-canvas/2d` لبناء الشروحات البرمجية والرسوم التوضيحية بـ TypeScript |
| FFmpeg Full Build | 9.1 | قص ودمج الفيديوهات، التلوين السينمائي Kodak LUTs / Curves، حبيبات 35mm Grain، ومطابقة الصوت loudnorm، 2383 |
| Habibi-TTS (GPU) | 0.1.3 | توليد صوت عربي ومصري طبيعي (MSA / EGV / SAU Specialized) + استنساخ الصوت محليًا على كارت RTX 4060 |
| rembg + OpenCV | 5.1.0 / 2.0.89 | عزل الأشخاص من الصور والفيديو (u2net_human_seg / birefnet-، portrait) لتأثير الكتابة خلف الشخص (Text Behind Person) |
| Python Media Tools | faster-whisper | تفريغ الصوت كلمة بكلمة للترجمة المتزامنة، بالإضافة إلى Pillow، edge-tts، yt-dlp، scenedetect |

---

## ٣. مكتبة التأثيرات الجاهزة والأكواد في الاستوديو (`src/effects/` و `public/sfx/`)

| الملف / الحزمة | الاسم | إيه اللي جواه |
|---|---|---|
| `TextBehindPerson.tsx` | الكتابة وراء الشخص (Depth Cutout) | نظام 4 طبقات متراكبة يدمج العناوين الضخمة خلف الشخص المعزول عبر `scripts\cutout_subject.py` |
| `KineticHook.tsx` | تأثيرات النصوص والهوك (Hook Type) | TextHookSlam (دخول سريع مع CameraMotionBlur)، TypewriterText (كتابة حرف بحرف مع مؤشر)، HighlighterSweep (تظليل بقلم الماركر) |
| Shotcraft + PixelFX | الشيتجز والرسوم الإعلانية والـ VFX | ShaderBackdrop (GLSL مخصص)، ShotcraftChart، PixelFXSprite (Crash Zoom + Axis Rescale)، GlassCard + حزمة SFX جاهزة |
| `ViralOverlays.tsx` | خدع الورق والجلبتش والهابيتز | HalftoneDotsBackdrop (حركة 10fps)، HandDrawnArrow (رسم أسهم ليفية)، KaraokeCaptionBar، RGBGlitchHeadline |

---

## ٤. التصنيف الكامل لجميع الـ 190 Skill المثبتة

### مهارات الاستوديو المخصصة والريلز (6 Skills)
video-motion-studio, viral-reels-effects, motion-color-typography, video-use, manim-video, video-shotcraft

### حزم iart للموشن والريلز والشورتس (31 Skills)
iart-ad-creative-video, iart-after-effects, iart-animated-infographic, iart-animation-principles, iart-beat-sync-editing, iart-caption-animation, iart-chart-animation, iart-color-motion, iart-countdown-video, iart-diagram-animation, iart-explainer-video, iart-isometric-animation, iart-kinetic-typography, iart-launch-video, iart-logo-animation, iart-lower-thirds, iart-map-animation, iart-motion-art-direction, iart-motion-background, iart-particle-system, iart-presentation-video, iart-remotion-video, iart-shader-glsl, iart-short-form-video, iart-shot-composition, iart-talking-head-b-roll, iart-testimonial-video, iart-text-message-animation, iart-threejs-animation, iart-whiteboard-animation, iart-wrapped-video

### حزمة Remocn & Remotion UI (19 Skills + 790 UI)
remotion-best-practices, remotion-captions, remotion-create, remotion-docs, remotion-elements, remotion-interactivity, remotion-license, remotion-maps, remotion-markup, remotion-multimedia, remotion-render, remotion-saas, remotion-studio, remotion-upgrade, remocn, remocn-add, remocn-changelog, remocn-setup, remocn-video

### حزمة 2026 Three.js & GSAP & Shaders (22 Skills)
threejs-animation, threejs-asset-pipeline, threejs-fundamentals, threejs-geometry, threejs-interaction, threejs-lighting, threejs-loaders, threejs-materials, threejs-performance, threejs-postprocessing, threejs-react-three-fiber, threejs-shaders, threejs-textures, shaders, gsap-core, gsap-frameworks, gsap-performance, gsap-plugins, gsap-react, gsap-scrolltrigger, gsap-timeline, gsap-utils

### الحزم HyperFrames & OpenMontage (93 Skills)
openmontage-3d-asset-generation, openmontage-acestep, openmontage-agents, openmontage-ai-video-gen, openmontage-atlas-cloud, openmontage-avatar-video, openmontage-azure-speech-to-text, openmontage-azure-text-to-speech, openmontage-beautiful-mermaid, openmontage-bfl-api, openmontage-canvas-procedural-animation, openmontage-character-animation-qa, openmontage-character-rigging, openmontage-comfyui, openmontage-create-video, openmontage-d3-viz, openmontage-dashscope, openmontage-doubao-tts, openmontage-elevenlabs, openmontage-faceswap, openmontage-ffmpeg, openmontage-fish-audio-tts, openmontage-flux-best-practices, openmontage-framer-motion, openmontage-gemini-omni, openmontage-grok-media, openmontage-gsap-*, openmontage-heygen, openmontage-hyperframes, openmontage-hyperframes-animation, openmontage-hyperframes-cli, openmontage-hyperframes-core, openmontage-hyperframes-creative, openmontage-hyperframes-media, openmontage-hyperframes-registry, openmontage-kling-official, openmontage-lottie-bodymovin, openmontage-ltx2, openmontage-lyria, openmontage-manim-composer, openmontage-manimce-best-practices, openmontage-manimgl-best-practices, openmontage-media-use, openmontage-minimax-h3, openmontage-motion-graphics, openmontage-music, openmontage-music-to-video, openmontage-pika-h3-flex, openmontage-playwright-recording, openmontage-pose-library-design, openmontage-provider-model-refresh, openmontage-provider-refresh-oct23, openmontage-remotion, openmontage-remotion-best-practices, openmontage-remotion-to-hyperframes, openmontage-seedance-2-0, openmontage-seedance-2-5, openmontage-setup-api-key, openmontage-sound-effects, openmontage-speech-to-text, openmontage-svg-character-animation, openmontage-synthetic-screen-recording, openmontage-tailwind-design-system, openmontage-text-to-speech, openmontage-threejs-*, openmontage-vercel-*, openmontage-video-*, openmontage-visual-style, openmontage-web-design-guidelines, openmontage-website-to-video

### التحصيم والألوان & FFmpeg & PixelFX & Motlab (10 Skills)
frontend-design, canvas-design, theme-factory, ffmpeg, ffmpeg-ffmpeg-skill, kajisho5-ffmpeg, pixelfx, motlab, motlab-motlab-assets, motlab-motlab-styles

---

## ملاحظة تشغيلية (آخر صفحة في الدليل)

توجد أيضًا 9 مسارات سابقة لـ `higgsfield-*` داخل المجلد العام، وثبت في القائمة الرئيسية (video-motion-studio) عدم استخدامها نهائيًا والاعتماد 100% على الأدوات المحلية المجانية أعلاه إلا إذا طلب خلاف ذلك.

---

## حاجات مش واضحة في الدليل نفسه

- الاسم «Remocn» مكتوب كده في الدليل (مش Remotion) في رقم ٢٤٤+٧٩٠ وفي اسم حزمة `remocn-*`. مش واضح لو ده اسم حزمة داخلية عندهم ولا غلطة كتابة.
- الأرقام 190 Skill / 790 UI / 244 مكون مش مرفق معاها طريقة عد أو قايمة كاملة (القوايم اللي فوق مجموعها أقل من 190، فممكن يكون فيه حزم مش مذكورة).
- إصدارات الحزم دي خاصة ببيئة الشخص التاني في تاريخ معين؛ مش معروف إذا كانت لسه شغالة أو متوافقة مع أي إعداد عندنا.
