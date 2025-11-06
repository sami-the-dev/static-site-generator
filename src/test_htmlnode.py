import unittest
from htmlnode import HTMLNode,LeafNode,ParentNode
from textnode import TextNode,text_node_to_html_node,TextType


class TestHTMLNode(unittest.TestCase):

    def test_props_to_html_basic(self):
        html_node = HTMLNode("<p>","Sayed Ahmed",None,{"class":"btn","id":"submit"})
        props_str = html_node.props_to_html()
        self.assertIn("class=btn",props_str)
        self.assertIn("id=submit",props_str)
        self.assertTrue(props_str == "" or props_str.startswith(" "))
    
    def test_props_values_with_spaces_and_quotes(self):
        props = {"title": 'Say "Hi" to Sami', "data-info": "multi word"}
        node = HTMLNode("<p>", "value", None, props)
        props_str = node.props_to_html()
        # Current implementation does not quote/escape values; ensure literal presence.
        self.assertIn('title=Say "Hi" to Sami', props_str)
        self.assertIn("data-info=multi word", props_str)
    
    def test_to_html_not_implemented(self):
        node = HTMLNode("<p>", "value", None, {})
        with self.assertRaises(NotImplementedError):
            node.to_html()
    
    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )


    def test_text(self):
        node = TextNode("This is a text node", TextType.TEXT)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, None)
        self.assertEqual(html_node.value, "This is a text node")
