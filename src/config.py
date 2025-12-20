"""
Configuration settings for PDF to Text with Vision converter.
"""

# Image filtering settings
MIN_IMAGE_SIZE = 60  # Minimum width/height in pixels
MIN_IMAGE_VARIANCE = 8  # Minimum variance to avoid blank images

# OpenRouter API settings
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
VLM_MODEL = "qwen/qwen-2.5-vl-7b-instruct:free"

# Vision model parameters
VLM_TEMPERATURE = 0.2  # Lower = more deterministic
VLM_MAX_TOKENS = 1200  # Maximum response length
VLM_TIMEOUT = 60  # API request timeout in seconds

# Output formatting
PAGE_SEPARATOR = "#" * 70
IMAGE_SEPARATOR = "=" * 60

# Improved prompt for vision model
VISION_ANALYSIS_PROMPT = """You are analyzing visual content from a technical document. Provide a clear, detailed description that would help someone understand the content without seeing the image.

For GRAPHS/CHARTS:
- Identify the type (line graph, bar chart, pie chart, scatter plot, etc.)
- Describe axes: labels, units, and scale ranges
- Explain the main trend or pattern shown
- Highlight key data points: peaks, valleys, intersections, or anomalies
- If there are multiple series, distinguish them clearly
- Mention any legends, gridlines, or annotations

For TABLES:
- Describe the table structure (rows × columns)
- Identify column headers and row labels
- Summarize the type of data presented
- Highlight any notable patterns, totals, or unusual values
- Mention units if present

For DIAGRAMS/FLOWCHARTS:
- Identify the type (flowchart, architecture diagram, process flow, etc.)
- Describe main components and their relationships
- Explain the flow or hierarchy
- Note any arrows, connections, or groupings
- Mention labels or annotations

For SCREENSHOTS/UI ELEMENTS:
- Describe the interface or application shown
- Note any buttons, menus, or interactive elements
- Explain what action or state is being demonstrated

For TEXT-HEAVY IMAGES:
- Read and transcribe the text accurately
- Preserve formatting cues (headings, bullet points, emphasis)
- Note any special formatting or layout

For PHOTOGRAPHS/ILLUSTRATIONS:
- Describe the subject matter clearly
- Note any labels, captions, or annotations
- Explain the relevance to the surrounding text if apparent

Be concise but thorough. Write in clear, professional language as if explaining to a colleague."""