
from modules.metadata import extract_metadata
from modules.visual_analysis import analyze_visuals
from modules.heatmap import generate_heatmap

image_path = "sample_data/sample_id.png"

print("\n========== VERIDEX MODULE TESTING ==========")

# Test 1: Metadata
print("\n1. METADATA TEST")

metadata = extract_metadata(image_path)
print(metadata)

# Test 2: Visual Analysis
print("\n2. VISUAL ANALYSIS TEST")

visual = analyze_visuals(image_path)
print(visual)

# Test 3: Heatmap
print("\n3. HEATMAP TEST")

heatmap = generate_heatmap(
    image_path,
    "static/results/heatmap.png"
)
print(heatmap)

# Final status
print("\n========== TEST SUMMARY ==========")

print("Metadata:", "PASSED" if metadata["success"] else "FAILED")
print("Visual Analysis:", "PASSED" if visual["success"] else "FAILED")
print("Heatmap:", "PASSED" if heatmap["success"] else "FAILED")
