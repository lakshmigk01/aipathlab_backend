SOURCE_DIR="../cobol_output_diagram"  # Change this to your source directory
DEST_DIR="../cobol_svg_diagram"  # Change this to your destination directory

# Create the destination directory if it doesn't exist
mkdir -p "$DEST_DIR"

# Iterate through each file in the source directory
for file in "$SOURCE_DIR"/*; do
    # Check if it's a file
    if [ -f "$file" ]; then
        # Get the base name of the file
        echo "Processing file $file"
        base_name=$(basename "$file")
        if [ -f "$DEST_DIR/${base_name%.svg}.svg" ]; then
            echo "File exists: $DEST_DIR/${base_name%.svg}.svg  Skipping"
        else
            # Copy the file to the destination with .svg suffix
            mmdc -i "$file" -o "$DEST_DIR/${base_name%.svg}.svg"
        fi

    fi
done