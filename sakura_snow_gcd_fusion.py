import cv2
import numpy as np
import time
import math

W, H = 1024, 1024
PHI = (1.0 + math.sqrt(5.0)) / 2.0
MAGIC_DECAY = 0.6180339887498948
PHASE_SHIFT = math.pi / 3.0000001

def generate_snow_planned_image(size):
    """6-fold Symmetric Zero-Entropy Snow Crystal (Base Manifold)"""
    img = np.zeros((size, size, 3), dtype=np.uint8)
    cx, cy = size // 2, size // 2

    y_grid, x_grid = np.ogrid[:size, :size]
    dx = x_grid - cx
    dy = y_grid - cy
    r = np.sqrt(dx**2 + dy**2)
    theta = np.arctan2(dy, dx)

    hex_wave = np.cos(6.0 * theta)
    snow_radius = (size * 0.36) * (0.78 + 0.22 * hex_wave)
    mask = r <= snow_radius

    norm_r = np.clip(r / (snow_radius + 1e-5), 0, 1)
    img[mask, 0] = (230 - norm_r[mask] * 60).astype(np.uint8)
    img[mask, 1] = (210 - norm_r[mask] * 80).astype(np.uint8)
    img[mask, 2] = (170 - norm_r[mask] * 70).astype(np.uint8)

    def draw_branch(x, y, angle, length, depth):
        if depth > 5 or length < 4:
            return
        nx = x + math.cos(angle) * length
        ny = y + math.sin(angle) * length
        val = max(40, min(250, 240 - depth * 28))
        cv2.line(img, (int(x), int(y)), (int(nx), int(ny)), (val, val - 15, val - 40), max(1, 4 - depth // 2))
        for k in (-1, 0, 1):
            draw_branch(nx, ny, angle + k * PHASE_SHIFT, length * (MAGIC_DECAY if k == 0 else 0.55), depth + 1)

    for i in range(6):
        draw_branch(cx, cy, i * (math.pi / 3.0), size * 0.16, 0)

    return img

def generate_sakura_source_image(size):
    """5-Petal Golden-Ratio Sakura Topology (Phase Overlay)"""
    img = np.zeros((size, size, 3), dtype=np.uint8)
    cx, cy = size // 2, size // 2

    y_grid, x_grid = np.ogrid[:size, :size]
    dx = x_grid - cx
    dy = y_grid - cy
    r = np.sqrt(dx**2 + dy**2)
    theta = np.arctan2(dy, dx) - math.pi / 2.0

    petal_wave = np.abs(np.cos(2.5 * theta))
    notch = 0.18 * np.exp(-((np.sin(5.0 * theta))**2) * 18.0)
    sakura_radius = (size * 0.42) * (0.25 + 0.75 * (petal_wave ** 0.65) - notch)

    mask = r <= sakura_radius
    norm_r = np.clip(r / (sakura_radius + 1e-5), 0, 1)

    img[mask, 0] = (140 + norm_r[mask] * 95).astype(np.uint8)
    img[mask, 1] = (60 + norm_r[mask] * 140).astype(np.uint8)
    img[mask, 2] = (235 + norm_r[mask] * 18).astype(np.uint8)

    for i in range(5):
        base_a = i * (2.0 * math.pi / 5.0) - math.pi / 2.0
        for spread in np.linspace(-0.35, 0.35, 9):
            a = base_a + spread
            ex = int(cx + math.cos(a) * (size * 0.38))
            ey = int(cy + math.sin(a) * (size * 0.38))
            cv2.line(img, (cx, cy), (ex, ey), (190, 120, 250), 1)

    return img

def process_image_sequential(planned_image, source_image):
    """
    Baseline Sequential Pixel Engine (GCD Subtraction + Modulo-256 Phase Overflow)
    Demonstrates per-pixel deterministic execution overhead in Python vs. Rust.
    """
    height, width, _ = planned_image.shape
    output_image = np.zeros_like(planned_image)
    total_pixels = height * width

    start_time = time.time()
    for y in range(height):
        for x in range(width):
            pixel_index = y * width + x
            elapsed_time = time.time() - start_time
            estimated_total_time = (elapsed_time / pixel_index) * total_pixels if pixel_index != 0 else 0
            remaining_time = estimated_total_time - elapsed_time

            if pixel_index % (total_pixels // 100) == 0:
                progress = (pixel_index / total_pixels) * 100
                print(f"Progress: {progress:.2f}% - Elapsed: {elapsed_time:.2f}s - Remaining: {remaining_time:.2f}s")

            original_rgb = planned_image[y, x]
            if np.array_equal(original_rgb, [0, 0, 0]) or np.array_equal(original_rgb, [255, 255, 255]):
                output_image[y, x] = original_rgb
                cv2.imshow('Rendering', output_image)
                cv2.waitKey(1)
                continue

            source_rgb = source_image[y, x]
            final_rgb = np.zeros(3, dtype=np.uint8)

            for i in range(3):
                val_a = int(original_rgb[i])
                val_b = int(source_rgb[i])

                g_i = math.gcd(val_a, val_b)
                if g_i == 0:
                    g_i = 1

                combined_value = val_a + val_b - g_i
                if combined_value > 255:
                    inverted_val = combined_value - 256
                    final_rgb[i] = np.clip(inverted_val, 0, 255)
                else:
                    final_rgb[i] = np.clip(combined_value, 0, 255)

            output_image[y, x] = final_rgb
            cv2.imshow('Rendering', output_image)
            cv2.waitKey(1)

    return output_image

if __name__ == "__main__":
    planned_snow = generate_snow_planned_image(W)
    source_sakura = generate_sakura_source_image(W)
    output_image = process_image_sequential(planned_snow, source_sakura)
    cv2.imwrite("sakura_snow_gcd_fusion.png", output_image)

