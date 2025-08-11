import re
import sys
import pandas as pd
from pathlib import Path
from youtube_transcript_api import (
    YouTubeTranscriptApi,
    TranscriptsDisabled,
    NoTranscriptFound,
    CouldNotRetrieveTranscript,
)

def extract_video_id(url_or_id: str) -> str:
    # Nhận cả URL lẫn ID rời (11 ký tự)
    m = re.search(r"(?:v=|youtu\.be/|shorts/)([A-Za-z0-9_-]{11})", url_or_id)
    if m:
        return m.group(1)
    # nếu đưa thẳng ID
    cand = url_or_id.strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", cand):
        return cand
    raise ValueError("Không nhận dạng được video_id từ input.")

def fetch_transcript(video_id: str, preferred_langs=('vi', 'en')):
    """
    Ưu tiên:
    1) Transcript đúng ngôn ngữ ưu tiên
    2) Lấy transcript đầu tiên có sẵn (bất kỳ ngôn ngữ)
    Trả về: (entries, language_label)
    """
    api = YouTubeTranscriptApi()
    try:
        # First try preferred languages
        entries = api.fetch(video_id, languages=preferred_langs)
        return entries, preferred_langs[0]
    except Exception:
        try:
            # Fallback to any available transcript
            entries = api.fetch(video_id)
            return entries, "auto"
        except Exception as e:
            # Handle specific exceptions
            if isinstance(e, TranscriptsDisabled):
                raise TranscriptsDisabled
            elif isinstance(e, NoTranscriptFound):
                raise NoTranscriptFound(video_id)
            elif isinstance(e, CouldNotRetrieveTranscript):
                raise CouldNotRetrieveTranscript
            else:
                raise e

def to_srt(entries):
    # Xuất SRT (hh:mm:ss,ms)
    def fmt_time(t):
        h = int(t // 3600)
        m = int((t % 3600) // 60)
        s = int(t % 60)
        ms = int((t - int(t)) * 1000)
        return f"{h:02}:{m:02}:{s:02},{ms:03}"

    lines = []
    for i, e in enumerate(entries, 1):
        start = e.start
        dur = e.duration
        end = start + dur
        text = e.text.replace("\n", " ").strip()
        lines += [str(i), f"{fmt_time(start)} --> {fmt_time(end)}", text, ""]
    return "\n".join(lines)

def main():
    if len(sys.argv) < 2:
        print("Usage: python get_yt_transcript.py <youtube_url_or_id> [out_dir]")
        sys.exit(1)

    url_or_id = sys.argv[1]
    out_dir = Path(sys.argv[2]) if len(sys.argv) >= 3 else Path("./output")
    out_dir.mkdir(parents=True, exist_ok=True)

    try:
        vid = extract_video_id(url_or_id)
    except ValueError as e:
        print(f"❌ {e}")
        sys.exit(1)

    try:
        entries, lang_label = fetch_transcript(vid, preferred_langs=('vi', 'en'))
    except TranscriptsDisabled:
        print("❌ Video tắt transcript trên YouTube.")
        sys.exit(2)
    except NoTranscriptFound:
        print("❌ Không tìm thấy transcript (kể cả auto/translate).")
        sys.exit(3)
    except CouldNotRetrieveTranscript:
        print("❌ Không truy xuất được transcript (có thể video private/region-locked).")
        sys.exit(4)
    except Exception as e:
        print(f"❌ Lỗi trong quá trình xử lý: {e}")
        sys.exit(5)

    # Lưu TXT / CSV / SRT
    plain_text = "\n".join([e.text for e in entries])
    (out_dir / f"{vid}.txt").write_text(plain_text, encoding="utf-8")

    # Convert FetchedTranscript objects to dictionaries for pandas DataFrame
    entries_dict = [{"start": e.start, "duration": e.duration, "text": e.text} for e in entries]
    df = pd.DataFrame(entries_dict)[["start", "duration", "text"]]
    df.to_csv(out_dir / f"{vid}.csv", index=False, encoding="utf-8-sig")

    srt_text = to_srt(entries)
    (out_dir / f"{vid}.srt").write_text(srt_text, encoding="utf-8")

    print(f"✅ Done. Ngôn ngữ/nhãn: {lang_label}")
    print(f"- TXT: {out_dir / f'{vid}.txt'}")
    print(f"- CSV: {out_dir / f'{vid}.csv'}")
    print(f"- SRT: {out_dir / f'{vid}.srt'}")

if __name__ == "__main__":
    main()
