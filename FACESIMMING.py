import pyautogui
import pydirectinput
import time
import os
import pyperclip 
import sys
import numpy as np
import cv2

def get_resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(os.path.abspath("."), relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)

IMAGE_DIR = get_resource_path("image")

BASE_WIDTH, BASE_HEIGHT = 1920, 1080
screen_width, screen_height = pyautogui.size()
rx = screen_width / BASE_WIDTH
ry = screen_height / BASE_HEIGHT

def get_c(x, y): return (int(x * rx), int(y * ry))

COORD = {
    "JoinGame": get_c(600, 540),
    "ServerSearch": get_c(1583, 190),
    "FirstServer": get_c(500, 330),
    "JoinBtn": get_c(1700, 950),
    "CancelBtn": get_c(1060, 730),
    "BackBtn": get_c(180, 880)
}

def smart_wait(img, timeout=3):
    filename = img if img.endswith('.png') else f"{img}.png"
    img_path = os.path.join(IMAGE_DIR, filename)
    
    if not os.path.exists(img_path):
        print(f"[ERROR] No file: {img_path}")
        return False

    try:
        img_array = np.fromfile(img_path, np.uint8)
        template = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        
        start = time.time()
        while time.time() - start < timeout:
            screenshot = pyautogui.screenshot()
            screenshot = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
            
            res = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, _ = cv2.minMaxLoc(res)
            
            if max_val >= 0.7: 
                return True
            time.sleep(0.1)
    except Exception as e:
        print(f"Match error: {e}")
        
    return False

def run_macro(sv_num):
    print(f"\n[SYSTEM] Macro Started for Server: {sv_num}")
    print("[SYSTEM] Please focus the Game Window. Starting in 5 seconds...")
    pyperclip.copy(str(sv_num)) 
    time.sleep(5)

    while True:
        pydirectinput.press('space')
        smart_wait('joingame', 3)
        pydirectinput.click(*COORD["JoinGame"])
        
        smart_wait('search', 3)
        pydirectinput.click(*COORD["ServerSearch"])
        time.sleep(0.3)
        pydirectinput.press(['ctrl', 'a'])
        pydirectinput.press('backspace')
        
        pydirectinput.keyDown('ctrl')
        pydirectinput.press('v')
        pydirectinput.keyUp('ctrl')
        pydirectinput.press('enter')
        print(f"[ACTION] Server {sv_num} pasted.")
        time.sleep(1.5)

        pydirectinput.click(*COORD["FirstServer"])
        time.sleep(0.5)
        pydirectinput.click(*COORD["JoinBtn"])

        if smart_wait('cancel_btn', 12):
            print("[EVENT] Queue Full/Failed. Retrying...")
            pydirectinput.click(*COORD["CancelBtn"])
            time.sleep(0.5)
            pydirectinput.click(*COORD["BackBtn"])
            time.sleep(0.5)
            pydirectinput.click(*COORD["BackBtn"]) 
        else:
            print("[SUCCESS] No error detected. Loading...")
            time.sleep(10)

if __name__ == "__main__":
    print("="*35)
    print("  FACE SIMMING  ")
    print("="*35)
    sv = input("Enter Server Number: ")
    if sv.isdigit(): run_macro(sv)
    else: print("Error: Numbers only."); time.sleep(2)