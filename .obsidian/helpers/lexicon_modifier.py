import os

# Configure the path here if needed
folder_path = r"../../lexicon" 

def parse_alias_from_header(line):
    """
    Given a Markdown H1 like "# G541 alias-text", return ("G541", "alias-text").
    Falls back to (None, None) if the structure is not as expected.
    """
    if not line:
        return None, None
    line = line.strip()
    if not line.startswith("# "):
        return None, None
    header = line.lstrip("#").strip()
    if not header:
        return None, None
    parts = header.split(maxsplit=1)
    if len(parts) == 1:
        return parts[0], None
    code, alias = parts[0], parts[1]
    return code, alias

def has_front_matter(lines):
    """
    Detect YAML front matter by checking if the very first non-empty line is '---'.
    """
    for ln in lines:
        if ln.strip() == "":
            continue
        return ln.strip() == "---"
    return False

def add_alias_block(lines, alias):
    """
    Prepend a YAML front matter block with the given alias.
    """
    block = ["---\n", "aliases:\n", "- " + alias + "\n", "---\n"]
    return block + lines

def transform_file(file_path):
    """
    Apply transformation in-place if needed:
    - Only for files whose first line starts with '# '.
    - Skip if there is already YAML front matter at the top.
    - Alias extracted as the portion after the Strong's code in the H1 line.
    """
    with open(file_path, "r+", encoding="utf-8") as f:
        lines = f.readlines()
        if not lines:
            return False
        if has_front_matter(lines):
            return False
        code, alias = parse_alias_from_header(lines[0])
        if alias:
            new_lines = add_alias_block(lines, alias)
            f.seek(0)
            f.truncate(0)
            f.writelines(new_lines)
            print("Updated: {0}".format(file_path))
            return True
    return False

def preview_for_directory(first_md_path):
    """
    Print the preview block for the first .md file in a directory.
    """
    with open(first_md_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    if not lines or not lines[0].startswith("# "):
        return
    _, alias = parse_alias_from_header(lines[0])
    if not alias:
        return
    print("--- Transformation Preview ---")
    print("Original first line:", lines[0].strip())
    print("Modified first few lines:")
    print("---")
    print("aliases:")
    print("- " + alias)
    print("---")
    print(lines[0].strip())
    print("--- End Transformation Preview ---")

def iter_markdown_files(root):
    for fname in sorted(os.listdir(root)):
        fp = os.path.join(root, fname)
        if os.path.isfile(fp) and fp.endswith(".md"):
            yield fp

def process_directory(directory_path):
    """
    Walk the tree; ask at every directory (including root) whether to edit files.
    For the first .md in a directory, show a preview and ask whether to continue;
    if not, skip the entire subdirectory.
    """
    abs_root = os.path.abspath(directory_path)

    # Deterministic breadth-first traversal
    queue = [abs_root]
    visited = set()

    while queue:
        current = queue.pop(0)
        if current in visited:
            continue
        visited.add(current)

        print("Do you want to edit files in {0} (y/n): ".format(current), end="")
        proceed = input().strip().lower()
        if proceed != "y":
            print("Skipping entire subdirectory: {0}".format(current))
            continue

        # Preview for the first .md in this directory (if any)
        first_md = None
        for fp in iter_markdown_files(current):
            first_md = fp
            break

        if first_md is not None:
            preview_for_directory(first_md)
            print("Do you want to continue with the transformation for this subdirectory? (y/n): ", end="")
            cont = input().strip().lower()
            if cont != "y":
                print("Skipping entire subdirectory: {0}".format(current))
                continue

        # Transform all .md files in this directory
        for fp in iter_markdown_files(current):
            transform_file(fp)

        # Enqueue children (sorted for stable order)
        try:
            entries = sorted(os.listdir(current))
        except FileNotFoundError:
            entries = []
        for name in entries:
            child = os.path.join(current, name)
            if os.path.isdir(child):
                queue.append(child)

def main():
    process_directory(folder_path)

if __name__ == "__main__":
    main()
