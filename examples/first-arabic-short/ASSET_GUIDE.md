# First Arabic Shorts — Asset Guide

## Project setup

Keep this folder structure:

```
first-arabic-short/
├── production.json
├── captions.srt
├── narration.mp3
└── media/
    ├── scene_01.jpg
    ├── scene_02.jpg
    ├── scene_03.jpg
    ├── scene_04.jpg
    └── scene_05.jpg
```

Create each image as a **vertical 9:16 image (1080 × 1920)**. Keep important subjects near the center because the renderer crops to fill the frame. Avoid text baked into images; add Arabic titles later in an editor if needed.

## Five image prompts

1. **scene_01.jpg — The hook**  
   Cinematic vertical 9:16 shot, a modern content creator looking at a laptop in a dark creative studio, a glowing blank idea card transforming into a video storyboard on screen, dramatic but realistic lighting, premium technology commercial, no readable text, no logos, center-safe composition.

2. **scene_02.jpg — The problem**  
   Vertical 9:16 realistic scene of an overwhelmed independent video creator at a desk, multiple editing windows and unfinished video timelines on monitors, notes and camera equipment, expressive but natural body language, cinematic documentary lighting, no readable text, no logos.

3. **scene_03.jpg — The AI workflow**  
   Vertical 9:16 polished futuristic content-production workspace, visual sequence represented by clean floating cards: idea bulb, script document, storyboard frames, subtitle lines, editing timeline, connected by subtle light trails, realistic interface aesthetic, no legible words, no logos.

4. **scene_04.jpg — Research and analytics**  
   Vertical 9:16 close-up of a large monitor showing abstract video analytics charts, trend curves, topic cards and side-by-side channel comparison panels, sophisticated data dashboard, realistic screen reflections, no readable numbers or brand logos.

5. **scene_05.jpg — The call to action**  
   Vertical 9:16 cinematic close-up of a smartphone displaying a generic finished vertical video preview, simple floating comment and follow icons, warm optimistic lighting, clean background with empty space in upper third for an Arabic call-to-action, no logos, no readable text.

## Voiceover script

Read in Egyptian Arabic, friendly and confident, medium pace (about 145 words per minute). Record all five paragraphs in one take, with a brief pause between them. Save as `narration.mp3` or `narration.wav`.

### Scene 1
تخيل إنك تقدر تعمل فيديو يوتيوب كامل من مجرد فكرة… من غير ما تكون مونتير أو كاتب محترف!

### Scene 2
أكبر مشكلة بتواجه صناع المحتوى مش التصوير بس. دي كمان اختيار فكرة مناسبة، وكتابة سكريبت جذاب، وتجهيز المشاهد والترجمة والمونتاج.

### Scene 3
لكن مع أدوات الذكاء الاصطناعي، تقدر تبدأ من فكرة، وتحولها إلى سكريبت، وتقسمها إلى مشاهد، وتجهز الترجمة، وبعدها تنتج الفيديو باستخدام أدوات المونتاج.

### Scene 4
والأهم إنك تقدر تحلل الموضوعات الرائجة، وتدرس المنافسين، وتختار أفكارًا عندها فرص أفضل لجذب الجمهور. دي مساعدة ذكية، مش ضمان للانتشار.

### Scene 5
هل تعتقد إن الذكاء الاصطناعي هيغير مستقبل صناعة المحتوى؟ اكتب رأيك في التعليقات، وتابعنا علشان تشوف التجربة كاملة!

## Render locally

1. Put the five images in `media/` with the exact filenames above.
2. Put your voice recording beside `production.json` as `narration.mp3`.
3. Install FFmpeg and make sure `ffmpeg` is available in PATH.
4. From the repository's `backend/` directory, run:

```bash
python render_video.py --manifest ../examples/first-arabic-short/production.json --project-dir ../examples/first-arabic-short --output ../examples/first-arabic-short/output.mp4 --voiceover ../examples/first-arabic-short/narration.mp3
```

The renderer also writes `output.srt`. It does not upload or publish the video. Review subtitle timing against the final recorded audio before publishing.
