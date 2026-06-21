import cv2
import numpy as np

def binary_to_text(binary_str):
    """ממיר מחרוזת של אפסים ואחדים לטקסט קריא"""
    text = ""
    # עוברים על המחרוזת בקפיצות של 8 (כי כל תו שווה 8 ביטים)
    for i in range(0, len(binary_str), 8):
        byte = binary_str[i:i+8]
        # מוודאים שיש לנו בייט שלם (8 תווים)
        if len(byte) == 8:
            try:
                # ממירים את הבייט מבינארי (בסיס 2) למספר, ואז לתו
                text += chr(int(byte, 2))
            except ValueError:
                text += "?" # במקרה של שגיאה בקריאה או תו לא חוקי
    return text

def precise_scan_and_decode(image_path, output_image="debug_scan.jpg", output_txt="decoded_message.txt"):
    # 1. טעינת התמונה
    img = cv2.imread(image_path)
    if img is None:
        print("Error: Could not read the image.")
        return

    # 2. מציאת המסגרת של חלון המשחק
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 60, 255, cv2.THRESH_BINARY)
    
    kernel_open = np.ones((11, 11), np.uint8)
    opened = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel_open)
    kernel_close = np.ones((81, 81), np.uint8)
    closed = cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel_close)
    
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    best_rect = None
    max_area = 0
    screen_area = img.shape[0] * img.shape[1]

    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        area = w * h
        if area > 100000 and area < screen_area * 0.95:
            if area > max_area:
                max_area = area
                best_rect = (x, y, w, h)

    if not best_rect:
        print("Could not find the game window.")
        return

    x, y, w, h = best_rect
    print(f"--- Game Window Found! X:{x}, Y:{y}, W:{w}, H:{h} ---")

    # 3. הגדרת שורת הסריקה והגדרות הקפיצה
    scan_y = y + 105
    binary_string = ""
    block_size = 12.5  # משתנה float כדי לתמוך בשינוי שלך
    start_x = x + 7
    end_x = x + w

    debug_img = img.copy()
    current_x_float = float(start_x)
    
    # 4. לולאת סריקה אחת ויחידה (השתמשתי ב-while כדי לתמוך ב-float)
    while round(current_x_float) < end_x:
        pixel_x = int(round(current_x_float))
        
        if pixel_x >= img.shape[1]: 
            break
            
        b, g, r = img[scan_y, pixel_x]
        
        # זיהוי צבע: שחור הוא 0, כל השאר הוא 1
        pixel_brightness = (b + g + r) / 3
        
        # אם הממוצע קטן מ-50, נחשיב את זה כשחור (0)
        if pixel_brightness < 2:
            binary_string += "0"
        else:
            binary_string += "1"
            
        # ציור נקודה ירוקה לדגימה
        cv2.circle(debug_img, (pixel_x, scan_y), 2, (0, 255, 0), -1)
        
        # קידום המיקום לפי ה-block_size המוגדר
        current_x_float += block_size

    # 5. ציור מסגרת וסימון שורת הסריקה
    cv2.rectangle(debug_img, (x, y), (x + w, y + h), (0, 0, 255), 3)
    cv2.line(debug_img, (x, scan_y - 3), (x + w, scan_y - 3), (0, 0, 255), 1)
    cv2.line(debug_img, (x, scan_y + 3), (x + w, scan_y + 3), (0, 0, 255), 1)
    cv2.imwrite(output_image, debug_img)

    # 6. המרה לטקסט ושמירה
    decoded_text = binary_to_text(binary_string)
    
    with open(output_txt, "w", encoding="utf-8") as f:
        f.write(f"Binary String (Len {len(binary_string)}):\n{binary_string}\n\n")
        f.write(f"Decoded Text:\n{decoded_text}\n")

    print(f"-> Saved debugging image to: {output_image}")
    print(f"-> Saved decoded text to: {output_txt}")
    print(f"\nDecoded Text:\n{decoded_text}")

# --- הפעלה ---
if __name__ == "__main__":
    my_screenshot = "image copy 4.png" # תחליף לשם של התמונה שלך
    precise_scan_and_decode(my_screenshot)