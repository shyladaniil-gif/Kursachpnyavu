#pragma once
#include "Container.h"
#include "Iterator.h"

template <typename T>
Container<T>::Container() : root(nullptr), count(0)
{
    std::cout << "constructor Container" << std::endl;
}

template <typename T>
Container<T>::Container(const Container& other)
    : root(copy_node(other.root, nullptr)), count(other.count)
{
    std::cout << "copy constructor Container" << std::endl;
}

template <typename T>
Container<T>::~Container()
{
    this->clear_node(this->root);
    std::cout << "destructor Container" << std::endl;
}

template <typename T>
Container<T>& Container<T>::operator=(const Container& other)
{
    if (this != &other)
    {
        Node* new_root = copy_node(other.root, nullptr);

        this->clear_node(this->root);
        this->root = new_root;
        this->count = other.count;
    }
    return *this;
}

template <typename T>
typename Container<T>::Node* Container<T>::copy_node(const Node* other, Node* parent) const
{
    if (!other)
        return nullptr;

    Node* copy = new Node(other->data, parent);
    copy->left = copy_node(other->left, copy);
    copy->right = copy_node(other->right, copy);

    return copy;
}

template <typename T>
void Container<T>::clear_node(Node* node)
{
    if (!node)
        return;

    clear_node(node->left);
    clear_node(node->right);

    delete node;
}

template <typename T>
typename Container<T>::Node* Container<T>::insert_node(Node* node, Node* parent, const T& value, bool& added)
{
    if (!node)
    {
        added = true;
        return new Node(value, parent);
    }

    if (value < node->data)
        node->left = insert_node(node->left, node, value, added);
    else if (value > node->data)
        node->right = insert_node(node->right, node, value, added);

    return node;
}

template <typename T>
typename Container<T>::Node* Container<T>::remove_node(Node* node, const T& value, bool& removed)
{
    if (!node)
        return nullptr;

    if (value < node->data)
    {
        node->left = remove_node(node->left, value, removed);
        if (node->left)
            node->left->parent = node;
        return node;
    }
    if (value > node->data)
    {
        node->right = remove_node(node->right, value, removed);
        if (node->right)
            node->right->parent = node;
        return node;
    }

    removed = true;

    if (!node->right)
    {
        Node* child = node->left;
        if (child)
            child->parent = node->parent;
        delete node;
        return child;
    }

    if (!node->left)
    {
        Node* child = node->right;
        if (child)
            child->parent = node->parent;
        delete node;
        return child;
    }

    // two children: replace with the smallest node of the right subtree
    Node* min_right = node->right;
    while (min_right->left)
        min_right = min_right->left;

    node->data = min_right->data;
    bool min_right_removed = false;
    node->right = remove_node(node->right, node->data, min_right_removed);
    if (node->right)
        node->right->parent = node;

    return node;
}

template <typename T>
const typename Container<T>::Node* Container<T>::find_node(const Node* node, const T& value) const
{
    if (!node)
        return nullptr;

    if (value < node->data)
        return find_node(node->left, value);
    if (value > node->data)
        return find_node(node->right, value);

    return node;
}

template <typename T>
void Container<T>::print_in_order(const Node* node) const
{
    if (!node)
        return;

    print_in_order(node->left);
    std::cout << node->data << "\n";
    print_in_order(node->right);
}

template <typename T>
void Container<T>::print_sideways(const Node* node, int level) const
{
    if (!node)
        return;

    print_sideways(node->right, level + 1);

    for (int i = 0; i < level; ++i)
        std::cout << "\t";
    std::cout << node->data << "\n";

    print_sideways(node->left, level + 1);
}

template <typename T>
typename Container<T>::Node* Container<T>::min_node(Node* node)
{
    if (!node)
        return nullptr;
    while (node->left)
        node = node->left;
    return node;
}

template <typename T>
typename Container<T>::Node* Container<T>::max_node(Node* node)
{
    if (!node)
        return nullptr;
    while (node->right)
        node = node->right;
    return node;
}

template <typename T>
bool Container<T>::add(const T& value)
{
    bool added = false;
    root = insert_node(root, nullptr, value, added);
    if (added) count++;
    return added;
}

template <typename T>
bool Container<T>::remove(const T& value)
{
    bool removed = false;
    root = remove_node(root, value, removed);
    if (removed) count--;
    return removed;
}

template <typename T>
const T* Container<T>::find(const T& value) const
{
    const Node* node = find_node(root, value);

    return node ? &node->data : nullptr;
}

template <typename T>
void Container<T>::print() const
{
    if (!root)
    {
        std::cout << "tree is empty" << std::endl;
        return;
    }

    std::cout << "tree structure" << std::endl;
    print_sideways(root, 0);

    std::cout << "sorted tree" << std::endl;
    print_in_order(root);
}

template <typename T>
void Container<T>::clear()
{
    clear_node(this->root);
    this->root = nullptr;
    this->count = 0;
}

template <typename T>
int Container<T>::size() const
{
    return count;
}

template <typename T>
bool Container<T>::is_empty() const
{
    return root == nullptr;
}

template <typename T>
Iterator<T> Container<T>::begin() const
{
    return Iterator<T>(min_node(root), root);
}

template <typename T>
Iterator<T> Container<T>::end() const
{
    return Iterator<T>(nullptr, root);
}
