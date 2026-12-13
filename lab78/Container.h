#pragma once

#include <iostream>

template <typename T>
class Iterator;

// Lab 7. Class "Container" - a binary search tree, reworked from the
// template class of lab 4: nodes now keep parent links (needed by the
// iterator), and traversal is done through the Iterator class.
template <typename T>
class Container
{
public:
    struct Node
    {
        T data;
        Node* right;
        Node* left;
        Node* parent;

        Node(const T& value, Node* parent = nullptr)
            : data(value), right(nullptr), left(nullptr), parent(parent)
        {
            std::cout << "constructor Node" << std::endl;
        }

        ~Node()
        {
            std::cout << "destructor Node" << std::endl;
        }
    };

private:
    Node* root;
    int count;

    Node* copy_node(const Node* other, Node* parent) const;
    void clear_node(Node* node);
    Node* insert_node(Node* node, Node* parent, const T& value, bool& added);
    Node* remove_node(Node* node, const T& value, bool& removed);
    const Node* find_node(const Node* node, const T& value) const;
    void print_in_order(const Node* node) const;
    void print_sideways(const Node* node, int level = 0) const;

public:
    static Node* min_node(Node* node);
    static Node* max_node(Node* node);

    Container();
    Container(const Container& other);
    ~Container();

    Container& operator=(const Container& other);

    bool add(const T& value);
    bool remove(const T& value);
    const T* find(const T& value) const;
    void print() const;
    void clear();
    int size() const;
    bool is_empty() const;

    // traversal through the Iterator class (in-order, sorted by key)
    Iterator<T> begin() const;
    Iterator<T> end() const;
};

#include "Container.tpp"
