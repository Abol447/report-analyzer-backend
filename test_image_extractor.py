from app.services.processing.image_extractor import ImageExtractor

extractor = ImageExtractor()

image_path = r"uploads/documents/2b470378063140eba832daf043da7417.png"

output_path = r"uploads/processed/sample.png"

result = extractor.save_processed_image(image_path=image_path, output_path=output_path)

print("Processed image saved:", result)
