"""CLI simulator — drive the full conversation engine without Twilio or any API.

Type the caller's answers in any of the five languages (native script or romanized).
The bot detects the language from your text, runs the same rule-based brain used on
the phone, recommends a policy, explains it, and writes a transcript to sessions/.

Usage:
    python simulator.py
    python simulator.py --lang hi      # set the starting language
"""

import argparse
import sys
import uuid

# Ensure native-script output/input works on Windows consoles (cp1252 by default).
for _stream in (sys.stdout, sys.stdin):
    try:
        _stream.reconfigure(encoding="utf-8")
    except Exception:
        pass

from app.core import dialog, language, session as session_mod
from app.core.session import Session


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", default="en", help="starting language (en/hi/mr/ta/kn)")
    args = ap.parse_args()

    sess = Session(session_id="sim-" + uuid.uuid4().hex[:8], current_lang=args.lang)
    session_mod.note_language(sess, args.lang)

    print("=" * 60)
    print("SecureHealth Insurance — Voice Bot Simulator")
    print("(type your answers; Ctrl+C to quit)")
    print("=" * 60)

    greeting = dialog.begin(sess)
    print(f"\nBOT [{sess.current_lang}]: {greeting}\n")

    try:
        while True:
            user_text = input("YOU: ").strip()
            if not user_text:
                continue
            detected = language.detect(user_text, fallback=sess.current_lang)
            reply, done = dialog.respond(sess, user_text, detected)
            print(f"\nBOT [{sess.current_lang}]: {reply}\n")
            if done:
                break
    except (KeyboardInterrupt, EOFError):
        print("\n[interrupted]")

    paths = session_mod.finalize(sess)
    print("-" * 60)
    print(f"Transcript saved:\n  {paths['json']}\n  {paths['txt']}")


if __name__ == "__main__":
    main()
