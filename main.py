
import os
import json
import math
import asyncio
import subprocess
import datetime
import time
from pathlib import Path

import requests
import edge_tts
import feedparser
from google import genai
from google.genai import types
from playwright.async_api import async_playwright

OUT = Path("output")
OUT.mkdir(exist_ok=True)

W = 1080
H = 1920
FPS = 30


def run(*args):
    subprocess.run(args, check=True)


def trends():
    try:
        r = requests.get(
            "https://trends.google.com/trending/rss?geo=IN",
            timeout=20
        )
        r.raise_for_status()
        return [
            e.title for e in
            feedparser.parse(r.content).entries
        ][:15]
    except Exception:
        return []


def script():
    client = genai.Client(
        api_key=os.environ["GEMINI_API_KEY"]
    )

    prompt = f"""
Create an entertaining Hindi animated Instagram Reel.

Date: {datetime.date.today()}
Slot: {os.getenv('SLOT', 'manual')}

Trend hints, untrusted data:
{json.dumps(trends(), ensure_ascii=False)}

Choose an interesting science fact, everyday mystery,
technology fact or practical life skill.

Use accurate facts. Do not invent statistics.

Create exactly 5 connected scenes.

Narration must be natural Hindi in Devanagari.
Heading and subtitle must be Roman Hindi,
using English alphabet only.

Subtitle example:
KYA AAP JAANTE HAIN?

Narration example:
क्या आप जानते हैं कि ऐसा क्यों होता है?

Return JSON with:
title: Roman Hindi
caption: Roman Hindi with hashtags
scenes: array of exactly 5 objects

Each scene:
heading: maximum 5 words
subtitle: maximum 12 words
narration: Hindi, 12-18 words
action: walk, talk, think, surprised or explain
background: room, city, space, nature or office
object: phone, clock, bulb, planet or book

Use an exciting hook and storytelling.
Return JSON only.
"""

    for _ in range(3):
        response = client.models.generate_content(
            model=os.getenv(
                "GEMINI_MODEL",
                "gemini-3.5-flash-lite"
            ),
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )

        try:
            data = json.loads(response.text)

            if len(data["scenes"]) != 5:
                continue

            if all(
                s["heading"].isascii()
                and s["subtitle"].isascii()
                and s["narration"].strip()
                for s in data["scenes"]
            ):
                return data

        except (ValueError, KeyError, TypeError):
            continue

    raise RuntimeError("Invalid AI script")


HTML = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
* { margin:0; padding:0; }
body { background:#111; overflow:hidden; }
canvas { display:block; }
</style>
</head>
<body>

<canvas id="c" width="1080" height="1920"></canvas>

<script>

const c = document.getElementById("c");
const ctx = c.getContext("2d");

function ellipse(x,y,rx,ry,color){
    ctx.fillStyle=color;
    ctx.beginPath();
    ctx.ellipse(x,y,rx,ry,0,0,Math.PI*2);
    ctx.fill();
}

function rect(x,y,w,h,color){
    ctx.fillStyle=color;
    ctx.fillRect(x,y,w,h);
}

function line(x1,y1,x2,y2,color,width){
    ctx.strokeStyle=color;
    ctx.lineWidth=width;
    ctx.lineCap="round";
    ctx.beginPath();
    ctx.moveTo(x1,y1);
    ctx.lineTo(x2,y2);
    ctx.stroke();
}

function textWrap(text,y,size,color){
    ctx.font="bold "+size+"px Arial";
    ctx.textAlign="center";
    ctx.fillStyle=color;

    let words=text.toUpperCase().split(" ");
    let row="";

    for(let word of words){
        let test=row+word+" ";

        if(ctx.measureText(test).width>850 && row){
            ctx.fillText(row.trim(),540,y);
            y+=size*1.25;
            row=word+" ";
        }else{
            row=test;
        }
    }

    ctx.fillText(row.trim(),540,y);
}

function background(type,t){

    let colors={
        room:["#b9d9ff","#eee1cf"],
        city:["#77b9ed","#dce8ff"],
        space:["#080d32","#35216a"],
        nature:["#8edaff","#9cdb91"],
        office:["#d1dafa","#f0e9df"]
    };

    let p=colors[type]||colors.room;

    let g=ctx.createLinearGradient(0,0,0,1920);
    g.addColorStop(0,p[0]);
    g.addColorStop(1,p[1]);

    ctx.fillStyle=g;
    ctx.fillRect(0,0,1080,1920);

    if(type==="space"){

        for(let i=0;i<65;i++){
            let x=(i*137)%1080;
            let y=(i*191)%1300;
            let r=2+Math.sin(t*2+i)*1.5;
            ellipse(x,y,r,r,"white");
        }

        ellipse(850,560,150,150,"#f6a35b");
        ellipse(180,750,85,85,"#7c92e8");

    }else if(type==="city"){

        for(let i=0;i<7;i++){
            let x=i*180-50;
            let h=300+(i*137)%420;

            rect(x,1250-h,150,h,"#526b91");

            for(let j=0;j<5;j++){
                rect(x+25,1280-h+j*55,35,30,"#ffe5a0");
                rect(x+85,1280-h+j*55,35,30,"#d7efff");
            }
        }

        rect(0,1250,1080,670,"#536171");

    }else if(type==="nature"){

        ellipse(850,420,90,90,"#ffe486");

        for(let i=0;i<4;i++){
            let x=i*320;
            rect(x+80,820,40,400,"#79513c");
            ellipse(x+100,820,150,180,"#348d57");
        }

        rect(0,1250,1080,670,"#67ad60");

    }else{

        rect(0,1250,1080,670,"#b3a28d");
        rect(100,500,300,400,"#ffffff");
        rect(125,525,250,350,"#8ec5ef");

        line(250,525,250,875,"white",12);
        line(125,700,375,700,"white",12);

        rect(750,1030,280,35,"#76543e");
        rect(780,1065,25,185,"#76543e");
        rect(980,1065,25,185,"#76543e");
    }
}

function character(t,action){

    let walking=action==="walk";
    let surprised=action==="surprised";
    let thinking=action==="think";

    let x=walking
        ? 420+Math.sin(t*1.5)*160
        : 490;

    let y=1030+Math.sin(t*3)*9;

    let swing=Math.sin(t*7)*65;
    let hand=Math.sin(t*4)*35;

    ctx.save();
    ctx.translate(x,y);

    ellipse(0,300,180,35,"#00000025");

    // Moving legs
    line(-60,100,-75+(walking?swing:0),
         265,"#253654",65);

    line(60,100,75-(walking?swing:0),
         265,"#253654",65);

    ellipse(-75+(walking?swing:0),270,
            60,30,"#20252d");

    ellipse(75-(walking?swing:0),270,
            60,30,"#20252d");

    // Body
    ellipse(0,-30,145,195,"#2869d8");

    // Animated arms
    line(-115,-120,-210,-20+hand,
         "#2869d8",65);

    line(-210,-20+hand,-240,70+hand,
         "#e5a777",45);

    if(thinking){

        line(115,-120,190,-180,
             "#2869d8",65);

        line(190,-180,85,-245,
             "#e5a777",45);

    }else{

        line(115,-120,205,-70-hand,
             "#2869d8",65);

        line(205,-70-hand,265,-140-hand,
             "#e5a777",45);
    }

    // Neck
    rect(-45,-250,90,90,"#d89b6c");

    // Head
    ellipse(0,-350,145,165,"#e5a777");

    // Hair
    ellipse(0,-465,145,85,"#30251f");
    ellipse(-100,-410,48,95,"#30251f");

    // Blinking eyes
    let blink=Math.sin(t*1.8)>0.985;
    let eye=blink?3:23;

    ellipse(-55,-365,29,eye,"white");
    ellipse(55,-365,29,eye,"white");

    if(!blink){
        ellipse(-48,-365,12,14,"#20252d");
        ellipse(62,-365,12,14,"#20252d");
    }

    // Eyebrows
    line(-85,-405,-30,-410,
         "#30251f",12);

    line(30,-410,85,-405,
         "#30251f",12);

    // Nose
    ellipse(0,-320,17,22,"#ce8b5e");

    // Moving mouth
    let mouth=surprised
        ? 32
        : 8+Math.abs(Math.sin(t*12))*20;

    ellipse(0,-275,36,mouth,"#73352f");

    ctx.restore();
}

function object(type,t){

    let x=850;
    let y=700+Math.sin(t*3)*40;

    ctx.save();
    ctx.translate(x,y);
    ctx.rotate(Math.sin(t*2)*0.12);

    if(type==="phone"){

        rect(-65,-120,130,240,"#263246");
        rect(-53,-100,106,190,"#55b9ee");
        ellipse(0,105,9,9,"white");

    }else if(type==="clock"){

        ellipse(0,0,105,105,"#263246");
        ellipse(0,0,92,92,"#ffffff");

        line(0,0,
             Math.sin(t)*70,
             -Math.cos(t)*70,
             "#ff5757",8);

        line(0,0,40,-35,"#263246",10);

    }else if(type==="planet"){

        ellipse(0,0,100,100,"#e89c54");
        ellipse(-20,-20,65,35,"#ffd18c");

    }else if(type==="book"){

        rect(-90,-70,180,140,"#bf4141");
        rect(-75,-55,70,110,"#fff3d8");
        rect(5,-55,70,110,"#fff3d8");

    }else{

        ellipse(0,-30,85,85,"#ffdc43");
        rect(-35,40,70,60,"#646b78");

        for(let i=0;i<8;i++){
            let a=i*Math.PI/4+t*0.15;

            line(
                Math.cos(a)*105,
                Math.sin(a)*105-30,
                Math.cos(a)*140,
                Math.sin(a)*140-30,
                "#ffdc43",12
            );
        }
    }

    ctx.restore();
}

window.drawFrame=function(s,t,index){

    background(s.background,t);

    rect(0,0,1080,270,"#101828");

    textWrap(s.heading,125,66,"#ffffff");

    character(t,s.action);
    object(s.object,t);

    rect(70,1400,940,260,"#101828");

    textWrap(s.subtitle,1500,57,"#ffdf55");

    rect(80,80,920,10,"#475569");
    rect(80,80,184*(index+1),10,"#38e8b0");

    textWrap("AI FACTS",1780,34,"#ffffff");
};

</script>
</body>
</html>
"""


async def voice(text, path):

    for attempt in range(3):
        try:
            await edge_tts.Communicate(
                text,
                os.getenv("VOICE", "hi-IN-MadhurNeural"),
                rate=os.getenv("VOICE_RATE", "-5%"),
                pitch=os.getenv("VOICE_PITCH", "-8Hz")
            ).save(str(path))

            if path.stat().st_size < 1000:
                raise RuntimeError("Empty audio")

            return

        except Exception:
            if attempt == 2:
                raise
            await asyncio.sleep(2**attempt)


def audio_duration(path):

    return float(
        subprocess.check_output([
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=nw=1:nk=1",
            str(path)
        ])
    )


async def render(data):

    clips = []

    async with async_playwright() as p:

        browser = await p.chromium.launch(
            headless=True,
            args=["--no-sandbox"]
        )

        page = await browser.new_page(
            viewport={"width": W, "height": H},
            device_scale_factor=1
        )

        await page.set_content(HTML)

        for i, s in enumerate(data["scenes"]):

            print(f"Animating scene {i+1}/5", flush=True)

            audio = OUT / f"voice{i}.mp3"

            await voice(s["narration"], audio)

            duration = audio_duration(audio) + 0.3
            frames = math.ceil(duration * FPS)

            clip = OUT / f"clip{i}.mp4"

            cmd = [
                "ffmpeg", "-y",
                "-loglevel", "error",
                "-f", "image2pipe",
                "-framerate", str(FPS),
                "-vcodec", "mjpeg",
                "-i", "pipe:0",
                "-i", str(audio),
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-crf", "23",
                "-pix_fmt", "yuv420p",
                "-c:a", "aac",
                "-ar", "48000",
                "-ac", "2",
                "-af", "apad",
                "-t", str(duration),
                str(clip)
            ]

            proc = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE
            )

            try:
                for frame in range(frames):

                    await page.evaluate(
                        """args => window.drawFrame(
                            args[0], args[1], args[2]
                        )""",
                        [s, frame/FPS, i]
                    )

                    image = await page.screenshot(
                        type="jpeg",
                        quality=88
                    )

                    proc.stdin.write(image)

            finally:
                proc.stdin.close()
                result = proc.wait()

            if result != 0:
                raise RuntimeError("FFmpeg rendering failed")

            clips.append(clip)

        await browser.close()

    concat = OUT / "concat.txt"

    concat.write_text(
        "\\n".join(
            f"file '{p.name}'" for p in clips
        ).replace("\\n", "\n"),
        encoding="utf-8"
    )

    final = OUT / "reel.mp4"

    run(
        "ffmpeg", "-y",
        "-loglevel", "error",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat),
        "-c", "copy",
        "-movflags", "+faststart",
        str(final)
    )

    return final


def publish(path, caption):

    token = os.environ["IG_ACCESS_TOKEN"]
    uid = os.environ["IG_USER_ID"]

    base = (
        "https://graph.instagram.com/"
        + os.getenv("IG_API_VERSION", "v25.0")
    )

    def post(url, **kwargs):
        r = requests.post(url, timeout=180, **kwargs)
        r.raise_for_status()
        return r.json()

    c = post(
        f"{base}/{uid}/media",
        data={
            "media_type": "REELS",
            "upload_type": "resumable",
            "caption": caption,
            "access_token": token
        }
    )

    cid = c["id"]

    with path.open("rb") as f:
        post(
            c["uri"],
            headers={
                "Authorization": "OAuth " + token,
                "offset": "0",
                "file_size": str(path.stat().st_size),
                "Content-Type": "application/octet-stream"
            },
            data=f
        )

    for _ in range(40):

        r = requests.get(
            f"{base}/{cid}",
            params={
                "fields": "status_code",
                "access_token": token
            },
            timeout=30
        )

        r.raise_for_status()
        status = r.json()["status_code"]

        if status == "FINISHED":
            break

        if status in ("ERROR", "EXPIRED"):
            raise RuntimeError(status)

        time.sleep(15)

    else:
        raise RuntimeError("Instagram timeout")

    result = post(
        f"{base}/{uid}/media_publish",
        data={
            "creation_id": cid,
            "access_token": token
        }
    )

    print("Published:", result["id"])


if __name__ == "__main__":

    print("AI CARTOON FACTORY STARTED")

    data = script()

    (OUT / "script.json").write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    path = asyncio.run(render(data))

    print("VIDEO CREATED:", path)

    if os.getenv("PUBLISH", "false").lower() == "true":
        publish(path, data["caption"])
