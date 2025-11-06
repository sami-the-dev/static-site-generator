import unittest

from textnode import TextNode, TextType

from textnode import (
    split_nodes_delimiter,
    extract_markdown_images,
    split_nodes_image,
    split_nodes_link,
    markdown_to_blocks,
    block_to_block_type,
    BlockType,
    markdown_to_html_node,
    extract_title,
)
from textnode import (
    split_nodes_delimiter,
    extract_markdown_images,
    split_nodes_image,
    split_nodes_link,
    text_to_textnodes,
)


class TestTextNode(unittest.TestCase):
    def test_eq(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertEqual(node, node2)

    def test_not_eq(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.CODE)

        self.assertNotEqual(node, node2)

    def test_url(self):
        url = "https://example.com/path"
        node = TextNode(url, TextType.URL)
        node2 = TextNode(url, TextType.URL)
        self.assertEqual(node, node2)

    def test_split_nodes_delimiter_code(self):
        node = TextNode("This is text with a `code block` word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        expected = [
            TextNode("This is text with a ", TextType.TEXT),
            TextNode("code block", TextType.CODE),
            TextNode(" word", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_split_nodes_delimiter_bold(self):
        node = TextNode("This is **bold** text", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
            TextNode(" text", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_split_nodes_delimiter_no_delimiter(self):
        node = TextNode("This is plain text", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        expected = [TextNode("This is plain text", TextType.TEXT)]
        self.assertEqual(new_nodes, expected)

    def test_split_nodes_delimiter_multiple_nodes(self):
        nodes = [
            TextNode("First `code` here", TextType.TEXT),
            TextNode("Second `block` there", TextType.TEXT),
        ]
        new_nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
        expected = [
            TextNode("First ", TextType.TEXT),
            TextNode("code", TextType.CODE),
            TextNode(" here", TextType.TEXT),
            TextNode("Second ", TextType.TEXT),
            TextNode("block", TextType.CODE),
            TextNode(" there", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_extract_markdown_images(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

    def test_split_nodes_image_single(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) here",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        expected = [
            TextNode("This is text with an ", TextType.TEXT),
            TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
            TextNode(" here", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_split_nodes_image_multiple(self):
        node = TextNode("![first](url1.png) and ![second](url2.png)", TextType.TEXT)
        new_nodes = split_nodes_image([node])
        expected = [
            TextNode("", TextType.TEXT),
            TextNode("first", TextType.IMAGE, "url1.png"),
            TextNode(" and ", TextType.TEXT),
            TextNode("second", TextType.IMAGE, "url2.png"),
            TextNode("", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_split_nodes_image_no_images(self):
        node = TextNode("This is plain text with no images", TextType.TEXT)
        new_nodes = split_nodes_image([node])
        expected = [TextNode("This is plain text with no images", TextType.TEXT)]
        self.assertEqual(new_nodes, expected)

    def test_split_nodes_link_single(self):
        node = TextNode(
            "This is text with a [link](https://example.com) here", TextType.TEXT
        )
        new_nodes = split_nodes_link([node])
        expected = [
            TextNode("This is text with a ", TextType.TEXT),
            TextNode("link", TextType.URL, "https://example.com"),
            TextNode(" here", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_split_nodes_link_multiple(self):
        node = TextNode("[first](url1.com) and [second](url2.com)", TextType.TEXT)
        new_nodes = split_nodes_link([node])
        expected = [
            TextNode("", TextType.TEXT),
            TextNode("first", TextType.URL, "url1.com"),
            TextNode(" and ", TextType.TEXT),
            TextNode("second", TextType.URL, "url2.com"),
            TextNode("", TextType.TEXT),
        ]
        self.assertEqual(new_nodes, expected)

    def test_split_nodes_link_no_links(self):
        node = TextNode("This is plain text with no links", TextType.TEXT)
        new_nodes = split_nodes_link([node])
        expected = [TextNode("This is plain text with no links", TextType.TEXT)]
        self.assertEqual(new_nodes, expected)

    def test_extract_title_simple(self):
        markdown = "# Hello"
        title = extract_title(markdown)
        self.assertEqual(title, "Hello")

    def test_extract_title_with_whitespace(self):
        markdown = "#   Hello World   "
        title = extract_title(markdown)
        self.assertEqual(title, "Hello World")

    def test_extract_title_multiline(self):
        markdown = "# My Title\n\nSome content here"
        title = extract_title(markdown)
        self.assertEqual(title, "My Title")

    def test_extract_title_with_leading_whitespace(self):
        markdown = "   #   Title with spaces   "
        title = extract_title(markdown)
        self.assertEqual(title, "Title with spaces")

    def test_extract_title_no_h1_raises_exception(self):
        markdown = "## This is h2\n\nSome content"
        with self.assertRaises(Exception) as context:
            extract_title(markdown)
        self.assertIn("No h1 header", str(context.exception))

    def test_extract_title_no_headers_raises_exception(self):
        markdown = "Just some plain text\n\nNo headers here"
        with self.assertRaises(Exception) as context:
            extract_title(markdown)
        self.assertIn("No h1 header", str(context.exception))

    def test_extract_title_h2_not_h1(self):
        markdown = "## This is h2\n# This is h1"
        title = extract_title(markdown)
        self.assertEqual(title, "This is h1")

    class TestTextNode(unittest.TestCase):
        def test_eq(self):
            node = TextNode("This is a text node", TextType.BOLD)
            node2 = TextNode("This is a text node", TextType.BOLD)
            self.assertEqual(node, node2)

        def test_not_eq(self):
            node = TextNode("This is a text node", TextType.BOLD)
            node2 = TextNode("This is a text node", TextType.CODE)
            self.assertNotEqual(node, node2)

        def test_url(self):
            url = "https://example.com/path"
            node = TextNode(url, TextType.URL)
            node2 = TextNode(url, TextType.URL)
            self.assertEqual(node, node2)

        def test_split_nodes_delimiter_code(self):
            node = TextNode("This is text with a `code block` word", TextType.TEXT)
            new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
            expected = [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" word", TextType.TEXT),
            ]
            self.assertEqual(new_nodes, expected)

        def test_split_nodes_delimiter_bold(self):
            node = TextNode("This is **bold** text", TextType.TEXT)
            new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
            expected = [
                TextNode("This is ", TextType.TEXT),
                TextNode("bold", TextType.BOLD),
                TextNode(" text", TextType.TEXT),
            ]
            self.assertEqual(new_nodes, expected)

        def test_split_nodes_delimiter_no_delimiter(self):
            node = TextNode("This is plain text", TextType.TEXT)
            new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
            expected = [TextNode("This is plain text", TextType.TEXT)]
            self.assertEqual(new_nodes, expected)

        def test_split_nodes_delimiter_multiple_nodes(self):
            nodes = [
                TextNode("First `code` here", TextType.TEXT),
                TextNode("Second `block` there", TextType.TEXT),
            ]
            new_nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
            expected = [
                TextNode("First ", TextType.TEXT),
                TextNode("code", TextType.CODE),
                TextNode(" here", TextType.TEXT),
                TextNode("Second ", TextType.TEXT),
                TextNode("block", TextType.CODE),
                TextNode(" there", TextType.TEXT),
            ]
            self.assertEqual(new_nodes, expected)

        def test_extract_markdown_images(self):
            matches = extract_markdown_images(
                "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
            )
            self.assertListEqual(
                [("image", "https://i.imgur.com/zjjcJKZ.png")], matches
            )

        def test_split_nodes_image_single(self):
            node = TextNode(
                "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) here",
                TextType.TEXT,
            )
            new_nodes = split_nodes_image([node])
            expected = [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" here", TextType.TEXT),
            ]
            self.assertEqual(new_nodes, expected)

        def test_split_nodes_image_multiple(self):
            node = TextNode("![first](url1.png) and ![second](url2.png)", TextType.TEXT)
            new_nodes = split_nodes_image([node])
            expected = [
                TextNode("", TextType.TEXT),
                TextNode("first", TextType.IMAGE, "url1.png"),
                TextNode(" and ", TextType.TEXT),
                TextNode("second", TextType.IMAGE, "url2.png"),
                TextNode("", TextType.TEXT),
            ]
            self.assertEqual(new_nodes, expected)

        def test_split_nodes_image_no_images(self):
            node = TextNode("This is plain text with no images", TextType.TEXT)
            new_nodes = split_nodes_image([node])
            expected = [TextNode("This is plain text with no images", TextType.TEXT)]
            self.assertEqual(new_nodes, expected)

        def test_split_nodes_link_single(self):
            node = TextNode(
                "This is text with a [link](https://example.com) here", TextType.TEXT
            )
            new_nodes = split_nodes_link([node])
            expected = [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("link", TextType.URL, "https://example.com"),
                TextNode(" here", TextType.TEXT),
            ]
            self.assertEqual(new_nodes, expected)

        def test_split_nodes_link_multiple(self):
            node = TextNode("[first](url1.com) and [second](url2.com)", TextType.TEXT)
            new_nodes = split_nodes_link([node])
            expected = [
                TextNode("", TextType.TEXT),
                TextNode("first", TextType.URL, "url1.com"),
                TextNode(" and ", TextType.TEXT),
                TextNode("second", TextType.URL, "url2.com"),
                TextNode("", TextType.TEXT),
            ]
            self.assertEqual(new_nodes, expected)

        def test_split_nodes_link_no_links(self):
            node = TextNode("This is plain text with no links", TextType.TEXT)
            new_nodes = split_nodes_link([node])
            expected = [TextNode("This is plain text with no links", TextType.TEXT)]
            self.assertEqual(new_nodes, expected)

        def test_text_to_textnodes_plain_text(self):
            text = "This is plain text."
            nodes = text_to_textnodes(text)
            expected = [TextNode("This is plain text.", TextType.TEXT)]
            self.assertEqual(nodes, expected)

        def test_text_to_textnodes_with_formatting(self):
            text = "Mix of **bold** and *italic* with `code`."
            nodes = text_to_textnodes(text)
            expected = [
                TextNode("Mix of ", TextType.TEXT),
                TextNode("bold", TextType.BOLD),
                TextNode(" and ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" with ", TextType.TEXT),
                TextNode("code", TextType.CODE),
                TextNode(".", TextType.TEXT),
            ]
            self.assertEqual(nodes, expected)

        def test_text_to_textnodes_links_and_images(self):
            text = "Link to [Example](https://example.com) and image ![Alt](image.png)"
            nodes = text_to_textnodes(text)
            expected = [
                TextNode("Link to ", TextType.TEXT),
                TextNode("Example", TextType.URL, "https://example.com"),
                TextNode(" and image ", TextType.TEXT),
                TextNode("Alt", TextType.IMAGE, "image.png"),
            ]
            self.assertEqual(nodes, expected)

        def test_markdown_to_blocks(self):
            md = """
                    This is **bolded** paragraph

                    This is another paragraph with _italic_ text and `code` here
                    This is the same paragraph on a new line

                    - This is a list
                    - with items
                """
            blocks = markdown_to_blocks(md)
            self.assertEqual(
                blocks,
                [
                    "This is **bolded** paragraph",
                    "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                    "- This is a list\n- with items",
                ],
            )

        def test_block_to_block_type_heading(self):
            block = "# This is a heading"
            result = block_to_block_type(block)
            self.assertEqual(result, BlockType.HEADING)

        def test_block_to_block_type_heading_multiple_levels(self):
            block = "### This is a level 3 heading"
            result = block_to_block_type(block)
            self.assertEqual(result, BlockType.HEADING)

        def test_block_to_block_type_code_block(self):
            block = "```\nprint('hello world')\n```"
            result = block_to_block_type(block)
            self.assertEqual(result, BlockType.CODE)

        def test_block_to_block_type_quote(self):
            block = "> This is a quote\n> with multiple lines"
            result = block_to_block_type(block)
            self.assertEqual(result, BlockType.QUOTE)

        def test_block_to_block_type_unordered_list_asterisk(self):
            block = "* Item 1\n* Item 2\n* Item 3"
            result = block_to_block_type(block)
            self.assertEqual(result, BlockType.UNORDERED_LIST)

        def test_block_to_block_type_unordered_list_dash(self):
            block = "- Item 1\n- Item 2\n- Item 3"
            result = block_to_block_type(block)
            self.assertEqual(result, BlockType.UNORDERED_LIST)

        def test_block_to_block_type_ordered_list(self):
            block = "1. First item\n2. Second item\n3. Third item"
            result = block_to_block_type(block)
            self.assertEqual(result, BlockType.ORDERED_LIST)

        def test_block_to_block_type_paragraph(self):
            block = "This is just a regular paragraph with no special formatting."
            result = block_to_block_type(block)
            self.assertEqual(result, BlockType.PARAGRAPH)

        def test_block_to_block_type_invalid_heading(self):
            block = "#This is not a heading"  # Missing space after #
            result = block_to_block_type(block)
            self.assertEqual(result, BlockType.PARAGRAPH)

        def test_block_to_block_type_partial_quote(self):
            block = "> This is a quote\nBut this line is not"
            result = block_to_block_type(block)
            self.assertEqual(result, BlockType.PARAGRAPH)

        def test_markdown_to_html_node_paragraph(self):
            markdown = "This is a simple paragraph."
            html_node = markdown_to_html_node(markdown)
            self.assertEqual(html_node.tag, "div")
            self.assertEqual(len(html_node.children), 1)
            self.assertEqual(html_node.children[0].tag, "p")

        def test_markdown_to_html_node_heading(self):
            markdown = "# This is a heading"
            html_node = markdown_to_html_node(markdown)
            self.assertEqual(html_node.tag, "div")
            self.assertEqual(len(html_node.children), 1)
            self.assertEqual(html_node.children[0].tag, "h1")

        def test_markdown_to_html_node_code_block(self):
            markdown = "```\nprint('hello')\n```"
            html_node = markdown_to_html_node(markdown)
            self.assertEqual(html_node.tag, "div")
            self.assertEqual(len(html_node.children), 1)
            self.assertEqual(html_node.children[0].tag, "pre")

        def test_markdown_to_html_node_quote(self):
            markdown = "> This is a quote\n> Second line"
            html_node = markdown_to_html_node(markdown)
            self.assertEqual(html_node.tag, "div")
            self.assertEqual(len(html_node.children), 1)
            self.assertEqual(html_node.children[0].tag, "blockquote")

        def test_markdown_to_html_node_unordered_list(self):
            markdown = "* Item 1\n* Item 2"
            html_node = markdown_to_html_node(markdown)
            self.assertEqual(html_node.tag, "div")
            self.assertEqual(len(html_node.children), 1)
            self.assertEqual(html_node.children[0].tag, "ul")
            self.assertEqual(len(html_node.children[0].children), 2)

        def test_markdown_to_html_node_ordered_list(self):
            markdown = "1. First\n2. Second"
            html_node = markdown_to_html_node(markdown)
            self.assertEqual(html_node.tag, "div")
            self.assertEqual(len(html_node.children), 1)
            self.assertEqual(html_node.children[0].tag, "ol")
            self.assertEqual(len(html_node.children[0].children), 2)

        def test_markdown_to_html_node_multiple_blocks(self):
            markdown = "# Heading\n\nParagraph text\n\n* List item"
            html_node = markdown_to_html_node(markdown)
            self.assertEqual(html_node.tag, "div")
            self.assertEqual(len(html_node.children), 3)
            self.assertEqual(html_node.children[0].tag, "h1")
            self.assertEqual(html_node.children[1].tag, "p")
            self.assertEqual(html_node.children[2].tag, "ul")

    if __name__ == "__main__":
        unittest.main()


if __name__ == "__main__":
    unittest.main()
