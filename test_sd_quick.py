"""
Quick test to verify Stable Diffusion is working.
"""
from diffusers import StableDiffusionPipeline
import torch

print("Testing Stable Diffusion...")
print("Loading model from cache...")

# Load model (should be instant since it's cached)
pipe = StableDiffusionPipeline.from_pretrained(
    "runwayml/stable-diffusion-v1-5",
    torch_dtype=torch.float32
)
pipe = pipe.to("mps" if torch.backends.mps.is_available() else "cpu")

print("✅ Model loaded successfully!")
print("Generating test image...")

# Generate a simple test
prompt = "professional product photography of Nike athletic shoes, studio lighting, white background"

with torch.no_grad():
    result = pipe(
        prompt=prompt,
        width=512,  # Smaller for faster test
        height=512,
        num_inference_steps=20  # Fewer steps for speed
    )

image = result.images[0]
output_path = "/Users/ravikumar/Desktop/meta API/sd_test_success.png"
image.save(output_path)

print(f"✅ SUCCESS! Image saved to: {output_path}")
print("Stable Diffusion is working!")

import subprocess
subprocess.run(['open', output_path])
