"""
Run this script once to copy all generated screenshots into the docs/images folder.
Just double-click or run: python copy_screenshots.py
"""
import shutil
import os

brain_dir = r'C:\Users\Acer\.gemini\antigravity-ide\brain\80f8de93-23be-4ae1-90a0-6c8d5491711e'
images_dir = r'G:\Jivesh data transfer\SEM 4.5 Summer PEP\Evening\MAIN PROJECT CREDIT\docs\images'

files = {
    'screenshot_login_1784195476559.png':    'fig4_login.png',
    'screenshot_dashboard_1784195490004.png': 'fig5_dashboard.png',
    'screenshot_loan_form_1784195510248.png': 'fig6_loan_form.png',
    'screenshot_shap_xai_1784195519557.png':  'fig7_xai_shap.png',
}

for src_name, dst_name in files.items():
    src = os.path.join(brain_dir, src_name)
    dst = os.path.join(images_dir, dst_name)
    shutil.copy(src, dst)
    print(f"Copied: {dst_name}")

print("\nAll 4 screenshots copied successfully to docs/images/")
