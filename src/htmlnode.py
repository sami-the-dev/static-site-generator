from typing import Optional,Dict
class HTMLNode:
    def __init__(self,tag:str,value:str,children,props):
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props
    
    def to_html(self):
        raise NotImplementedError
    
    def props_to_html(self):

        if not self.props:
            return ""

        html_props = ""
        for prop_name,prop_value in self.props.items():
            html_props += f" {prop_name}={prop_value}"
        
        return html_props


    def __repr__(self):
        return f"{self.tag}, {self.value}, {self.children}, {self.props}"
    

class LeafNode(HTMLNode):
    def __init__(self,tag,value,props:Optional[Dict[str,object]]=None):
        super().__init__(tag,value,None,props)
      


    def to_html(self):
        if self.value is None and self.tag != "img":
            raise ValueError
        
        if not self.tag:
            return self.value or ""
        
        props = super().props_to_html()
        
        # Handle self-closing tags like img
        if self.tag == "img":
            return f"<{self.tag}{props} />"
        
        return f"<{self.tag}{props}>{self.value or ''}</{self.tag}>"



class ParentNode(HTMLNode):
    def __init__(self, tag, children, props:Optional[Dict[str,object]]=None):
        super().__init__(tag, None, children, props)


    def to_html(self):

        if not self.tag:
            raise ValueError

        if not self.children:
            raise ValueError("No Childrens was passed") 
        
        parent = f"<{self.tag}>"

        for item in self.children:

            html_item = item.to_html()
            parent += html_item
        
        parent += f"</{self.tag}>"
        return parent


