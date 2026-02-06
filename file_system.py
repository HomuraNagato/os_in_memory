
class Node:

    def __init__(self, path: str):
        self.path = path
        self.name = path.split("/")[-1]

    def __str__(self):
        return self.name

    def __repr__(self):
        return self.name

    def __eq__(self, compare: str):
        return self.path == compare

class FileNode(Node):

    def __init__(self, path: str, content = ""):
        Node.__init__(self, path)
        self.content = content

class DirectoryNode(Node):

    def __init__(self, path: str):
        Node.__init__(self, path)
        self.children = []


class FileSystem:

    def __init__(self):
        self.root = DirectoryNode("/")

    def _get_path_as_array(self, path: str) -> list[str]:
        # an array that navigates to path
        # /a/b//c.txt -> [a, b, c.txt]
        paths = path.split("/")
        paths = [ x for x in paths if x ]
        return paths

    def _get_path_as_str(self, path: list[str]) -> str:
        # reciprocal of _get_path_as_array
        return "/" + "/".join(path)

    def _get_node(self, target: str) -> Node:
        # search through filesystem to find node that has path equal to target

        res = None
        nodes = [ self.root ]

        while nodes:
            
            cur_node = nodes.pop(0)

            if cur_node == target:
                res = cur_node
                break
                
            if isinstance(cur_node, DirectoryNode):
                nodes = nodes + cur_node.children

        return res
        
    def mkdir(self, target: str) -> DirectoryNode:
        # make directory (and parent directories as well) if doesn't exist
        # otherwise do nothing
        paths = self._get_path_as_array(target)
        cur_node = self.root
        cur_path = ""
        print("making directory for", target, paths)

        for path in paths:

            cur_path += "/" + path

            if cur_path in cur_node.children:
                cur_node = self._get_node(cur_path)
                continue

            new_node = DirectoryNode(cur_path)
            cur_node.children.append(new_node)
            print(f"made new directory node {new_node}")

            cur_node = new_node

        return cur_node

    def make_file(self, path: str, content = ""):
        # pseudo shell command to make and populate a file
        # a la - echo "text to input" >> {path}
        paths = self._get_path_as_array(path)

        if len(paths) == 1:
            pnode = self.root
        else:
            parent_path = self._get_path_as_str(paths[:-1])
            pnode = self._get_node(parent_path)

        if not pnode:
            raise Exception(f"parent directory not found, {parent_path} should be made first")
        
        node = FileNode(path, content)
        pnode.children.append(node)
        print(f"file {path} created")

    def ls(self, path: str) -> list[str]:
        # list all directories and files at current directory as a list of strings
        cur_node = self._get_node(path)
        if not cur_node: # directory doesn't exist
            return []

        children = [ x.name for x in cur_node.children ]
        return children

    def cat(self, path: str) -> str:
        # read the contents of a file
        node = self._get_node(path)

        if not isinstance(node, FileNode):
            raise Exception(f"{path} is not a file, unable to read")

        return node.content

    def cp(self, path_a: str, path_b: str):
        # make B if necessary
        # copy all directories and files within A into B

        node_a = self._get_node(path_a)
        node_b = self._get_node(path_b)

        if not node_a:
            raise Exception(f"{path_a} doesn't exist, unable to copy")

        if not node_b:
            node_b = self.mkdir(path_b)

        for child in node_a.children:

            if isinstance(child, FileNode):
                fname = path_b + "/" + child.name
                new_file = self.make_file(fname, child.content)

            elif isinstance(child, DirectoryNode):
                fpath = path_b + "/" + child.name
                self.cp(child, fpath)

    def mv(self, path_a: str, path_b: str):
        # change pointer from file or directory A to be B
        # overwrite B if exists?

        node_a = self._get_node(path_a)
        node_b = self._get_node(path_b)

        if not node_a:
            raise Exception(f"{path_a} doesn't exist, unable to move")

        if not node_b:
            node_b = self.mkdir(path_b)

        # make list of all nodes then replace their paths to point from b
        all_objects = node_a.children
        directories = [ x for x in node_a.children if isinstance(x, DirectoryNode) ]

        while directories:

            child_dir = directories.pop(0)
            if isinstance(child_dir, DirectoryNode):
                all_objects = all_objects + child_dir.children
                directories = directories + [ x for x in child_dir.children if isinstance(x, DirectoryNode) ]

        for obj in all_objects:
            obj.path = obj.path.replace(path_a, path_b)

        node_b.children = node_a.children
        node_a.children = []
        print(f"moved contents of {path_a} into {path_b}")

    def rm(self, path: str):
        # will delete file if exists
        # will delete directory and all children objects if exists
        pdir = "/".join(path.split("/")[:-1]) or self.root
        pnode = self._get_node(pdir)
        pnode.children = [ x for x in pnode.children if x.path != path ]

if __name__ == "__main__":

    fs = FileSystem()

    file_a = FileNode("/a/b.txt")
    dir_b = DirectoryNode("/a/b")
    fs.mkdir("/a/b")
    fs.mkdir("/a/b//c")
    fs.mkdir("/a/e")

    fs.make_file("/a/tmp.txt", "a temporary file")
    print(fs.ls("/a"))

    print(fs.cat("/a/tmp.txt"))

    fs.cp("/a", "/b")
    print(fs.ls("/b"))
    print(fs.ls("/b/b"))
    print(fs.ls("/b/b/c"))

    fs.mv("/a", "/t/a")
    print(fs.ls("/a"))    
    print(fs.ls("/t/a"))
    print(fs.ls("/t/a/b"))    

    fs.rm("/b")
