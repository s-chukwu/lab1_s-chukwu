#!/bin/bash

# Configuration
SOURCE="grades.csv"
DEST_DIR="archive"
LOG="organizer.log"

echo "--- Starting Archival Process ---"

# Archive Directory Safety Check
if [ -e "$DEST_DIR" ]; then
    if [ ! -d "$DEST_DIR" ]; then
        echo "CRITICAL ERROR: A file named '$DEST_DIR' exists but it is NOT a folder."
        echo "Please delete or rename the file '$DEST_DIR' and try again."
        exit 1
    fi
else
    mkdir "$DEST_DIR" || { echo "ERROR: Could not create folder '$DEST_DIR'. Check permissions."; exit 1; }
    echo "Created archive directory."
fi

# Source File Existence Check
if [ ! -f "$SOURCE" ]; then
    echo "ERROR: '$SOURCE' not found in the current directory. Nothing to archive."
    exit 1
fi

# Generate Timestamp
TIMESTAMP=$(date +"%Y%m%d-%H%M%S")
ARCHIVE_FILE="grades_$TIMESTAMP.csv"

# Perform the Move (Rename and Archive)
if mv "$SOURCE" "$DEST_DIR/$ARCHIVE_FILE" 2>/dev/null; then

    # Reset Workspace (Create new file with correct headers)
    echo "assignment,group,score,weight" > "$SOURCE"

    # Secure Logging
    echo "[$TIMESTAMP] SUCCESS: $SOURCE moved to $DEST_DIR/$ARCHIVE_FILE" >> "$LOG"

    echo "SUCCESS: File archived as $ARCHIVE_FILE"
    echo "A fresh $SOURCE template has been created."
else
    echo "CRITICAL ERROR: Failed to archive the file. Ensure you have write permissions."
    exit 1
fi
