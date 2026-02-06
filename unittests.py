
import pytest

from file_system import FileSystem

def test_mkdir():

    fs = FileSystem()

    fs.mkdir("/a/b")
    assert fs.ls("/") == ["a"]
    assert fs.ls("/a") == ["b"]
    assert fs.ls("/a/b") == []

def test_create_file():

    fs = FileSystem()

    # check file is make normally
    fs.mkdir("/a/b")
    fpath = "/a/b/tmp.txt"
    content = "content of temp file"
    fs.make_file(fpath, content)
    node = fs._get_node(fpath)
    assert node.content == content

    # check exception is raised for no parent directory
    with pytest.raises(Exception) as excinfo:
        fs.make_file("/a/b/c/tmp.txt")
    assert "parent directory not found" in str(excinfo.value)

def test_ls():

    fs = FileSystem()

    fs.mkdir("/a/b/c")
    fs.mkdir("/a/e")
    fs.make_file("/a/tmp.txt")
    expected = ["b", "e", "tmp.txt"]

    assert fs.ls("/a") == expected

    assert fs.ls("/d") == []

def test_cat():

    fs = FileSystem()

    fs.mkdir("/a/b")
    fpath = "/a/b/tmp.txt"
    content = "content of temp file"
    fs.make_file(fpath, content)

    assert fs.cat(fpath) == content

def test_cp():

    fs = FileSystem()

    fs.mkdir("/a/b/c")
    fs.mkdir("/a/e")
    fs.make_file("/a/tmp.txt")

    fs.cp("/a", "/t/a")
    expected_at_a = [ "b", "e", "tmp.txt" ]
    expected_at_ab = [ "c" ]

    assert fs.ls("/t/a") == expected_at_a
    assert fs.ls("/t/a/b") == expected_at_ab

def test_mv():

    fs = FileSystem()

    fs.mkdir("/a/b/c")
    fs.mkdir("/a/e")
    fs.make_file("/a/tmp.txt")

    fs.mv("/a", "/t/a")
    expected_at_a = [ "b", "e", "tmp.txt" ]
    expected_at_ab = [ "c" ]

    assert fs.ls("/t/a") == expected_at_a
    assert fs.ls("/t/a/b") == expected_at_ab
    assert fs.ls("/a") == []

def test_rm():

    fs = FileSystem()

    fs.mkdir("/a/b/c")
    fs.mkdir("/a/e")
    fs.make_file("/a/tmp.txt")

    fs.rm("/a/e")
    expected = [ "b", "tmp.txt"]
    
    assert fs.ls("/a") == expected

    fs.rm("/a")
    assert fs.ls("/") == []
