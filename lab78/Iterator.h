#pragma once

#include "Container.h"
#include <cstddef>
#include <iterator>

// Lab 7. Class "Iterator" - a bidirectional iterator over the Container
// (binary search tree). Iterating with ++ gives the elements in ascending
// key order (in-order traversal). The class provides standard traits, so
// generic algorithms work with it as with any STL iterator.
template <typename T>
class Iterator
{
    friend class Container<T>;

public:
    using iterator_category = std::bidirectional_iterator_tag;
    using value_type = T;
    using difference_type = std::ptrdiff_t;
    using pointer = T*;
    using reference = T&;
    using Node = typename Container<T>::Node;

private:
    Node* current;   // current node, nullptr == end()
    Node* root;      // tree root (needed for -- from end())

    Iterator(Node* current, Node* root) : current(current), root(root)
    {
    }

public:
    Iterator() : current(nullptr), root(nullptr)
    {
    }

    reference operator*() const
    {
        return current->data;
    }

    pointer operator->() const
    {
        return &current->data;
    }

    // in-order successor
    Iterator& operator++()
    {
        if (!current)
            return *this;

        if (current->right)
        {
            current = current->right;
            while (current->left)
                current = current->left;
        }
        else
        {
            Node* parent = current->parent;
            while (parent && current == parent->right)
            {
                current = parent;
                parent = parent->parent;
            }
            current = parent;
        }
        return *this;
    }

    Iterator operator++(int)
    {
        Iterator tmp(*this);
        ++(*this);
        return tmp;
    }

    // in-order predecessor
    Iterator& operator--()
    {
        if (!current)
        {
            // predecessor of end() is the rightmost node
            current = root;
            if (current)
                while (current->right)
                    current = current->right;
            return *this;
        }

        if (current->left)
        {
            current = current->left;
            while (current->right)
                current = current->right;
        }
        else
        {
            Node* parent = current->parent;
            while (parent && current == parent->left)
            {
                current = parent;
                parent = parent->parent;
            }
            current = parent;
        }
        return *this;
    }

    Iterator operator--(int)
    {
        Iterator tmp(*this);
        --(*this);
        return tmp;
    }

    bool operator==(const Iterator& other) const
    {
        return current == other.current;
    }

    bool operator!=(const Iterator& other) const
    {
        return current != other.current;
    }
};
