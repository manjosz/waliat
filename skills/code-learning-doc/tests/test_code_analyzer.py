#!/usr/bin/env python3
"""
代码分析脚本单元测试
"""

import unittest
import tempfile
import shutil
import os
import json
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from code_analyzer import CodeAnalyzer


class TestCodeAnalyzer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.test_dir = tempfile.mkdtemp()
        cls.analyzer = None

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, 'test_dir') and os.path.exists(cls.test_dir):
            shutil.rmtree(cls.test_dir)

    def test_cpp_file_detection(self):
        analyzer = CodeAnalyzer(self.test_dir, 'cpp')
        self.assertTrue(analyzer._is_source_file('main.cpp'))
        self.assertTrue(analyzer._is_source_file('header.h'))
        self.assertTrue(analyzer._is_source_file('header.hpp'))
        self.assertFalse(analyzer._is_source_file('main.py'))
        self.assertFalse(analyzer._is_source_file('README.md'))

    def test_python_file_detection(self):
        analyzer = CodeAnalyzer(self.test_dir, 'python')
        self.assertTrue(analyzer._is_source_file('main.py'))
        self.assertFalse(analyzer._is_source_file('main.cpp'))

    def test_java_file_detection(self):
        analyzer = CodeAnalyzer(self.test_dir, 'java')
        self.assertTrue(analyzer._is_source_file('Main.java'))
        self.assertFalse(analyzer._is_source_file('main.py'))

    def test_go_file_detection(self):
        analyzer = CodeAnalyzer(self.test_dir, 'go')
        self.assertTrue(analyzer._is_source_file('main.go'))
        self.assertFalse(analyzer._is_source_file('main.py'))

    def test_rust_file_detection(self):
        analyzer = CodeAnalyzer(self.test_dir, 'rust')
        self.assertTrue(analyzer._is_source_file('main.rs'))
        self.assertFalse(analyzer._is_source_file('main.py'))

    def test_cpp_analysis(self):
        cpp_file = os.path.join(self.test_dir, 'test.cpp')
        with open(cpp_file, 'w', encoding='utf-8') as f:
            f.write('''
#include <iostream>
#include <string>
#include "CustomHeader.h"

class TestClass {
public:
    void testMethod();
    int testFunc(int a, int b);
};

void TestClass::testMethod() {
    std::cout << "Hello" << std::endl;
}

int testFunc(int a, int b) {
    return a + b;
}
''')

        analyzer = CodeAnalyzer(self.test_dir, 'cpp')
        analyzer._analyze_file(cpp_file)

        self.assertEqual(len(analyzer.analysis_result['files']), 1)
        file_info = analyzer.analysis_result['files'][0]

        self.assertIn('<iostream>', file_info['imports'])
        self.assertIn('<string>', file_info['imports'])
        self.assertIn('CustomHeader.h', file_info['imports'])
        self.assertIn('TestClass', file_info['classes'])

    def test_python_analysis(self):
        py_file = os.path.join(self.test_dir, 'test.py')
        with open(py_file, 'w', encoding='utf-8') as f:
            f.write('''
import os
import sys
from typing import List, Dict
from collections import defaultdict

class TestClass:
    def __init__(self):
        self.name = "test"

    def test_method(self, value):
        return value * 2

def test_function(x, y):
    return x + y

def main():
    obj = TestClass()
    result = obj.test_method(10)
    print(result)

if __name__ == "__main__":
    main()
''')

        analyzer = CodeAnalyzer(self.test_dir, 'python')
        analyzer._analyze_file(py_file)

        self.assertEqual(len(analyzer.analysis_result['files']), 1)
        file_info = analyzer.analysis_result['files'][0]

        self.assertIn('import os', file_info['imports'])
        self.assertIn('import sys', file_info['imports'])
        self.assertIn('from typing import List, Dict', file_info['imports'])
        self.assertIn('TestClass', file_info['classes'])
        self.assertIn('test_method', file_info['functions'])
        self.assertIn('test_function', file_info['functions'])
        self.assertIn('main', file_info['functions'])

    def test_java_analysis(self):
        java_file = os.path.join(self.test_dir, 'Main.java')
        with open(java_file, 'w', encoding='utf-8') as f:
            f.write('''
package com.example;

import java.util.List;
import java.util.ArrayList;
import java.io.IOException;

public class Main {
    private String name;

    public Main(String name) {
        this.name = name;
    }

    public void printName() {
        System.out.println(name);
    }

    public static void main(String[] args) {
        Main obj = new Main("Test");
        obj.printName();
    }
}
''')

        analyzer = CodeAnalyzer(self.test_dir, 'java')
        analyzer._analyze_file(java_file)

        self.assertEqual(len(analyzer.analysis_result['files']), 1)
        file_info = analyzer.analysis_result['files'][0]

        self.assertIn('java.util.List', file_info['imports'])
        self.assertIn('java.util.ArrayList', file_info['imports'])
        self.assertIn('java.io.IOException', file_info['imports'])
        self.assertIn('Main', file_info['classes'])
        self.assertIn('printName', file_info['functions'])
        self.assertIn('main', file_info['functions'])

    def test_go_analysis(self):
        go_file = os.path.join(self.test_dir, 'main.go')
        with open(go_file, 'w', encoding='utf-8') as f:
            f.write('''
package main

import (
    "fmt"
    "os"
    "net/http"
)

type Config struct {
    Name string
    Port int
}

func main() {
    fmt.Println("Starting server...")
    http.ListenAndServe(":8080", nil)
}

func initConfig() *Config {
    return &Config{
        Name: "test",
        Port: 8080,
    }
}
''')

        analyzer = CodeAnalyzer(self.test_dir, 'go')
        analyzer._analyze_file(go_file)

        self.assertEqual(len(analyzer.analysis_result['files']), 1)
        file_info = analyzer.analysis_result['files'][0]

        self.assertIn('fmt', file_info['imports'])
        self.assertIn('os', file_info['imports'])
        self.assertIn('net/http', file_info['imports'])
        self.assertIn('Config', file_info['classes'])

    def test_rust_analysis(self):
        rust_file = os.path.join(self.test_dir, 'main.rs')
        with open(rust_file, 'w', encoding='utf-8') as f:
            f.write('''
use std::collections::HashMap;
use std::io;

struct Config {
    name: String,
    port: u16,
}

impl Config {
    fn new() -> Self {
        Config {
            name: String::from("test"),
            port: 8080,
        }
    }

    fn print_config(&self) {
        println!("Name: {}, Port: {}", self.name, self.port);
    }
}

fn main() {
    let config = Config::new();
    config.print_config();
}

fn helper_function() -> i32 {
    42
}
''')

        analyzer = CodeAnalyzer(self.test_dir, 'rust')
        analyzer._analyze_file(rust_file)

        self.assertEqual(len(analyzer.analysis_result['files']), 1)
        file_info = analyzer.analysis_result['files'][0]

        self.assertIn('std::collections::HashMap', file_info['imports'])
        self.assertIn('std::io', file_info['imports'])
        self.assertIn('Config', file_info['classes'])
        self.assertIn('main', file_info['functions'])
        self.assertIn('helper_function', file_info['functions'])

    def test_language_normalization(self):
        analyzer = CodeAnalyzer(self.test_dir, 'C++')
        self.assertEqual(analyzer.language, 'cpp')

        analyzer = CodeAnalyzer(self.test_dir, 'PYTHON')
        self.assertEqual(analyzer.language, 'python')

        analyzer = CodeAnalyzer(self.test_dir, 'JS')
        self.assertEqual(analyzer.language, 'javascript')

    def test_supported_languages(self):
        expected = ['c++', 'cpp', 'python', 'java', 'go', 'rust', 'javascript', 'typescript']
        self.assertEqual(sorted(CodeAnalyzer.SUPPORTED_LANGUAGES), sorted(expected))


class TestDocGenerator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.test_dir = tempfile.mkdtemp()

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, 'test_dir') and os.path.exists(cls.test_dir):
            shutil.rmtree(cls.test_dir)

    def test_config_loader(self):
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
        from doc_generator import ConfigLoader

        config_dir = os.path.join(os.path.dirname(__file__), '..', 'config')
        loader = ConfigLoader(config_dir)

        self.assertIsInstance(loader.library_descriptions, dict)
        self.assertIsInstance(loader.project_config, dict)

    def test_library_analyzer(self):
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
        from doc_generator import ConfigLoader, LibraryAnalyzer

        config_dir = os.path.join(os.path.dirname(__file__), '..', 'config')
        loader = ConfigLoader(config_dir)
        analyzer = LibraryAnalyzer(loader)

        lib_name = analyzer.extract_library_name('boost/shared_ptr.h')
        self.assertEqual(lib_name, 'Boost')

        lib_name = analyzer.extract_library_name('ffmpeg/avcodec.h')
        self.assertEqual(lib_name, 'FFmpeg')

        lib_name = analyzer.extract_library_name('openssl/ssl.h')
        self.assertEqual(lib_name, 'OpenSSL')

    def test_template_renderer(self):
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
        from doc_generator import TemplateRenderer

        template_path = os.path.join(os.path.dirname(__file__), '..', 'templates', 'guide_template.md')
        renderer = TemplateRenderer(template_path)

        variables = {
            'project_name': 'TestProject',
            'programming_language': 'Python'
        }

        content = renderer.render(variables)
        self.assertIn('TestProject', content)
        self.assertIn('Python', content)


if __name__ == '__main__':
    unittest.main()