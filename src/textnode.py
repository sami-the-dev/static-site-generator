from enum import Enum
from htmlnode import LeafNode
import re
from htmlnode import ParentNode


class TextType(Enum):
    TEXT = "text"
    BOLD = "bold"
    ITALIC = "italic"
    CODE = "code"
    URL = "URL"
    IMAGE = "image"


class TextNode:
    def __init__(self, text: str, text_type: TextType, url=None):
        self.text = text
        self.text_type = text_type
        self.url = url

    def __eq__(self, other):
        if not isinstance(other, TextNode):
            return NotImplemented
        return (
            self.text == other.text
            and self.text_type == other.text_type
            and other.url == self.url
        )

    def __repr__(self):
        return f"TextNode({self.text}, {self.text_type}, {self.url})"


def text_node_to_html_node(textNode: TextNode):
    match (textNode.text_type):
        case TextType.TEXT:
            return LeafNode(None, textNode.text)
        case TextType.BOLD:
            return LeafNode("b", textNode.text)
        case TextType.ITALIC:
            return LeafNode("i", textNode.text)
        case TextType.CODE:
            return LeafNode("code", textNode.text)
        case TextType.URL:
            return LeafNode("a", textNode.text, {"href": textNode.url})
        case TextType.IMAGE:
            return LeafNode("img", None, {"src": textNode.url, "alt": textNode.text})
        case _:
            raise Exception("No Valid Text node was provided")


def split_nodes_delimiter(old_nodes, delimiter, text_type):
    new_nodes = []
    for node in old_nodes:
        # Only split plain text nodes — preserve formatting on already-typed nodes
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue

        parts = node.text.split(delimiter)
        # When splitting, text between delimiters will be at odd indices
        for i, part in enumerate(parts):
            if i % 2 == 1:
                new_nodes.append(TextNode(part, text_type))
            else:
                new_nodes.append(TextNode(part, TextType.TEXT))
    return new_nodes


def extract_markdown_images(text):
    matches = re.findall(r"!\[([^\[\]]*)\]\(([^\(\)]*)\)", text)
    return matches


def extract_markdown_links(text):
    matches = re.findall(r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)", text)
    return matches


def split_nodes_image(old_nodes):
    new_nodes = []
    pattern = r"!\[([^\[\]]*)\]\(([^\(\)]*)\)"
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue
        matches = list(re.finditer(pattern, node.text))
        if not matches:
            new_nodes.append(node)
            continue
        last_index = 0
        for match in matches:
            start, end = match.span()
            chunk = node.text[last_index:start]
            new_nodes.append(TextNode(chunk, TextType.TEXT))
            alt_text = match.group(1)
            url = match.group(2)
            new_nodes.append(TextNode(alt_text, TextType.IMAGE, url))
            last_index = end
        chunk = node.text[last_index:]
        new_nodes.append(TextNode(chunk, TextType.TEXT))
    return new_nodes


def split_nodes_link(old_nodes):
    new_nodes = []
    pattern = r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)"
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue
        matches = list(re.finditer(pattern, node.text))
        if not matches:
            new_nodes.append(node)
            continue
        last_index = 0
        for match in matches:
            start, end = match.span()
            chunk = node.text[last_index:start]
            new_nodes.append(TextNode(chunk, TextType.TEXT))
            link_text = match.group(1)
            url = match.group(2)
            new_nodes.append(TextNode(link_text, TextType.URL, url))
            last_index = end
        chunk = node.text[last_index:]
        new_nodes.append(TextNode(chunk, TextType.TEXT))
    return new_nodes


def text_to_textnodes(text):
    nodes = [TextNode(text, TextType.TEXT)]
    nodes = split_nodes_delimiter(nodes, "**", TextType.BOLD)
    nodes = split_nodes_delimiter(nodes, "__", TextType.BOLD)
    nodes = split_nodes_delimiter(nodes, "*", TextType.ITALIC)
    nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
    nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
    nodes = split_nodes_link(nodes)
    nodes = split_nodes_image(nodes)
    return [node for node in nodes if node.text or node.text_type != TextType.TEXT]


def markdown_to_blocks(markdown):
    blocks = markdown.split("\n\n")
    striped_blocks = [block.strip() for block in blocks if block.strip()]

    return striped_blocks


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"


def block_to_block_type(block) -> BlockType:

    # Check for heading (1-6 # characters followed by space)
    if re.match(r"^#{1,6} ", block):
        return BlockType.HEADING

    # Check for code block (starts and ends with ```)
    if block.startswith("```") and block.endswith("```"):
        return BlockType.CODE

    # Check for quote (every line starts with >)
    lines = block.split("\n")
    if all(line.startswith(">") for line in lines):
        return BlockType.QUOTE

    # Check for unordered list (every line starts with * or -)
    if all(re.match(r"^[*-] ", line) for line in lines):
        return BlockType.UNORDERED_LIST

    # Check for ordered list (every line starts with number. )
    if all(re.match(r"^\d+\. ", line) for line in lines):
        return BlockType.ORDERED_LIST

    # Default to paragraph
    return BlockType.PARAGRAPH


def text_to_children(text):
    text_nodes = text_to_textnodes(text)
    children = []
    for text_node in text_nodes:
        html_node = text_node_to_html_node(text_node)
        children.append(html_node)
    return children


def markdown_to_html_node(markdown):
    blocks = markdown_to_blocks(markdown)
    block_nodes = []

    for block in blocks:
        block_type = block_to_block_type(block)

        if block_type == BlockType.PARAGRAPH:
            children = text_to_children(block)
            block_nodes.append(ParentNode("p", children))

        elif block_type == BlockType.HEADING:
            level = len(block.split(" ")[0])  # Count # characters
            heading_text = block[level + 1 :]  # Remove # and space
            children = text_to_children(heading_text)
            block_nodes.append(ParentNode(f"h{level}", children))

        elif block_type == BlockType.CODE:
            code_text = block[3:-3]  # Remove ``` from start and end
            code_node = text_node_to_html_node(TextNode(code_text, TextType.TEXT))
            pre_node = ParentNode("pre", [code_node])
            block_nodes.append(pre_node)

        elif block_type == BlockType.QUOTE:
            quote_text = "\n".join(line[1:].strip() for line in block.split("\n"))
            children = text_to_children(quote_text)
            block_nodes.append(ParentNode("blockquote", children))

        elif block_type == BlockType.UNORDERED_LIST:
            li_nodes = []
            for line in block.split("\n"):
                item_text = line[2:]  # Remove "* " or "- "
                children = text_to_children(item_text)
                li_nodes.append(ParentNode("li", children))
            block_nodes.append(ParentNode("ul", li_nodes))

        elif block_type == BlockType.ORDERED_LIST:
            li_nodes = []
            for line in block.split("\n"):
                item_text = re.sub(r"^\d+\. ", "", line)  # Remove number and ". "
                children = text_to_children(item_text)
                li_nodes.append(ParentNode("li", children))
            block_nodes.append(ParentNode("ol", li_nodes))

    return ParentNode("div", block_nodes)


def extract_title(markdown):
    """
    Extracts the h1 header (line starting with a single #) from markdown.
    Returns the title with # and whitespace stripped.
    Raises an exception if no h1 header is found.
    """
    lines = markdown.split("\n")
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("# ") and not stripped.startswith("##"):
            # Found h1 header - extract title
            title = stripped[2:].strip()  # Remove "# " and strip whitespace
            return title
    
    # No h1 header found
    raise Exception("No h1 header found in markdown")
