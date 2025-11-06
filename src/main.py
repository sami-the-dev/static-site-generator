from textnode import TextNode, TextType, markdown_to_html_node, extract_title
import os
import shutil
import sys


def copy_static_to_public(src_dir="static", dest_dir="public"):
    # Delete destination directory if it exists
    if os.path.exists(dest_dir):
        shutil.rmtree(dest_dir)
        print(f"Deleted existing directory: {dest_dir}")

    # Create destination directory
    os.makedirs(dest_dir, exist_ok=True)
    print(f"Created directory: {dest_dir}")

    # Copy contents recursively
    _copy_directory_contents(src_dir, dest_dir)


def _copy_directory_contents(src, dest):
    if not os.path.exists(src):
        print(f"Source directory does not exist: {src}")
        return

    for item in os.listdir(src):
        src_path = os.path.join(src, item)
        dest_path = os.path.join(dest, item)

        if os.path.isfile(src_path):
            shutil.copy2(src_path, dest_path)
            print(f"Copied file: {src_path} -> {dest_path}")
        elif os.path.isdir(src_path):
            os.makedirs(dest_path, exist_ok=True)
            print(f"Created directory: {dest_path}")
            _copy_directory_contents(src_path, dest_path)


def generate_page(from_path, template_path, dest_path, basepath="/"):
    """
    Generates an HTML page from a markdown file using a template.
    
    Args:
        from_path: Path to the markdown file
        template_path: Path to the HTML template file
        dest_path: Path where the generated HTML file should be written
    """
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    
    # Read the markdown file
    with open(from_path, "r", encoding="utf-8") as f:
        markdown_content = f.read()
    
    # Read the template file
    with open(template_path, "r", encoding="utf-8") as f:
        template_content = f.read()
    
    # Convert markdown to HTML
    html_node = markdown_to_html_node(markdown_content)
    html_content = html_node.to_html()
    
    # Extract the title
    title = extract_title(markdown_content)
    
    # Replace placeholders in template
    final_html = template_content.replace("{{ Title }}", title)
    final_html = final_html.replace("{{ Content }}", html_content)

    # Normalize basepath: ensure it starts and ends with '/'
    if not basepath:
        basepath = "/"
    if not basepath.startswith("/"):
        basepath = "/" + basepath
    if not basepath.endswith("/"):
        basepath = basepath + "/"

    # Replace absolute-rooted href/src with basepath-prefixed versions
    # e.g. href="/foo -> href="/basepath/foo
    final_html = final_html.replace('href="/', f'href="{basepath}')
    final_html = final_html.replace("href='/", f"href='{basepath}")
    final_html = final_html.replace('src="/', f'src="{basepath}')
    final_html = final_html.replace("src='/", f"src='{basepath}")
    
    # Create destination directory if it doesn't exist
    dest_dir = os.path.dirname(dest_path)
    if dest_dir and not os.path.exists(dest_dir):
        os.makedirs(dest_dir, exist_ok=True)
    
    # Write the final HTML to file
    with open(dest_path, "w", encoding="utf-8") as f:
        f.write(final_html)


def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath="/"):
    """
    Walks the content directory and generates an HTML page for every markdown file found.

    Args:
        dir_path_content: Path to the content directory to crawl (e.g. 'content')
        template_path: Path to the template HTML file
        dest_dir_path: Destination base directory to write generated pages (e.g. 'public' or 'docs')
        basepath: The base URL path to prefix absolute links/src (should start and end with '/')
    """
    print(f"Generating pages recursively from {dir_path_content} -> {dest_dir_path} using {template_path} (basepath={basepath})")

    if not os.path.exists(dir_path_content):
        print(f"Content directory does not exist: {dir_path_content}")
        return

    for root, dirs, files in os.walk(dir_path_content):
        for filename in files:
            if not filename.lower().endswith(".md"):
                continue

            from_path = os.path.join(root, filename)
            # compute relative path from content dir and change extension to .html
            rel_path = os.path.relpath(from_path, dir_path_content)
            rel_html = rel_path[:-3] + ".html"  # replace .md with .html
            dest_path = os.path.join(dest_dir_path, rel_html)

            # ensure destination directory exists
            dest_parent = os.path.dirname(dest_path)
            if dest_parent and not os.path.exists(dest_parent):
                os.makedirs(dest_parent, exist_ok=True)

            generate_page(from_path, template_path, dest_path, basepath)


    # (old duplicate removed)


def main():
    # Read basepath from CLI (first argument). Default to '/'
    basepath = "/"
    if len(sys.argv) > 1:
        basepath = sys.argv[1]

    # Destination directory for generated site (for GitHub Pages use 'docs')
    dest_dir = "docs"

    # Delete anything in the destination directory and copy static files
    copy_static_to_public(src_dir="static", dest_dir=dest_dir)

    # Generate pages for every markdown file found in content/ using template.html
    generate_pages_recursive(
        "content",
        "template.html",
        dest_dir,
        basepath,
    )


if __name__ == "__main__":
    main()
