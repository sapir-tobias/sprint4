import cv2
import numpy as np

def find_game_window(image_path, output_path="detected_game.png"):
    # 1. Load the screenshot
    img = cv2.imread(image_path)
    if img is None:
        print(f"Error: Could not load image from {image_path}")
        return None

    # 2. Convert from BGR to HSV color space (much better for color detection)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # 3. Define the purple color range in HSV
    # The game's purple background is a light/pastel violet/blue-purple.
    # HSV scales in OpenCV: H: 0-180, S: 0-255, V: 0-255
    lower_purple = np.array([110, 40, 100])
    upper_purple = np.array([140, 180, 255])

    # 4. Create a binary mask where purple pixels are white (255) and others are black (0)
    mask = cv2.inRange(hsv, lower_purple, upper_purple)

    # 5. Clean up the mask using morphology (removes small noise/dots inside the game)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 15))
    mask_cleaned = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    # 6. Find contours (shapes) of the white areas in the mask
    contours, _ = cv2.findContours(mask_cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if not contours:
        print("No matching color regions found.")
        return None

    # 7. Find the largest contour (the main game window background)
    largest_contour = max(contours, key=cv2.contourArea)
    
    # Get the bounding box coordinates: x, y, width, height
    x, y, w, h = cv2.boundingRect(largest_contour)
    
    # --- Optional: Adjust for the top window title bar ("The Matlam's Hardest Game") ---
    # The dark gray menu/title bar is right above the purple. Let's include it if it exists.
    title_bar_height = 38  # Approximate pixel height of the top black/gray bar
    y_adjusted = max(0, y - title_bar_height)
    h_adjusted = h + title_bar_height

    print(f"Game found at -> X: {x}, Y: {y_adjusted}, Width: {w}, Height: {h_adjusted}")

    # 8. Save a visualization (draw a green rectangle around it)
    visual_img = img.copy()
    cv2.rectangle(visual_img, (x, y_adjusted), (x + w, y_adjusted + h_adjusted), (0, 255, 0), 3)
    cv2.imwrite(output_path, visual_img)
    print(f"Saved visualization to {output_path}")

    # 9. Crop the game window out
    cropped_game = img[y_adjusted:y_adjusted+h_adjusted, x:x+w]
    cv2.imwrite("cropped_game.png", cropped_game)
    print("Saved cropped game to cropped_game.png")

    return (x, y_adjusted, w, h_adjusted)

# --- Run the Code ---
# Replace 'screenshot.jpg' with the actual path to your file
coordinates = find_game_window('frames\frame_1.png.jpg')