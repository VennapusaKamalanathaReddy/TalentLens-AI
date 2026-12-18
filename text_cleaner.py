import re

def clean_text(text: str) -> str:
    """
    Cleans the input text by:
      - converting it to lowercase,
      - removing unnecessary symbols (while preserving technical terms like C++, C#, .NET, Node.js),
      - removing repeated spaces.
      
    :param text: The raw text extracted from a resume.
    :return: Cleaned text string.
    """
    if not text:
        return ""
        
    # 1. Convert to lowercase
    cleaned = text.lower()
    
    # 2. Normalize whitespace characters (replace newlines, tabs, and returns with a space)
    cleaned = re.sub(r"[\r\n\t\s]+", " ", cleaned)
    
    # 3. Protect specific technical terms that contain special characters
    # We substitute these with safe temporary placeholders
    protection_map = {
        r"\bc\+\+": "___cpp___",
        r"\bc\#": "___csharp___",
        r"(?<!\w)\.net\b": "___dotnet___",
        r"\bci/cd\b": "___cicd___",
        r"\bnext\.js\b": "___nextjs___",
        r"\bvue\.js\b": "___vuejs___",
        r"\bnode\.js\b": "___nodejs___",
        r"\breact\.js\b": "___reactjs___",
        r"\basp\.net\b": "___aspdotnet___"
    }
    
    for pattern, placeholder in protection_map.items():
        cleaned = re.compile(pattern, re.IGNORECASE).sub(placeholder, cleaned)
        
    # 4. Remove all punctuation and symbols except alpha-numeric and whitespace
    # Non-alphanumeric and non-space characters are replaced with space
    cleaned = re.sub(r"[^\w\s]", " ", cleaned)
    
    # 5. Restore the protected technical terms to their proper format
    restoration_map = {
        "___cpp___": "c++",
        "___csharp___": "c#",
        "___dotnet___": ".net",
        "___cicd___": "ci/cd",
        "___nextjs___": "next.js",
        "___vuejs___": "vue.js",
        "___nodejs___": "node.js",
        "___reactjs___": "react.js",
        "___aspdotnet___": "asp.net"
    }
    
    for placeholder, original in restoration_map.items():
        cleaned = cleaned.replace(placeholder, original)
        
    # 6. Collapse multiple spaces into a single space and strip leading/trailing spaces
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    
    return cleaned
