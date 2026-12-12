#pragma once
#include "BinaryTree.h"
#include <sstream>
#include <string>

namespace binary_tree_detail
{
    // For clocks the short name is the brand; for other types (e.g. int)
    // fall back to the usual operator<< representation.
    template <typename T>
    auto nodeLabel(const T& value, int) -> decltype(value.getBrand())
    {
        return value.getBrand();
    }

    template <typename T>
    std::string nodeLabel(const T& value, long)
    {
        std::ostringstream os;
        os << value;
        return os.str();
    }

    template <typename T>
    std::string nodeLabel(const T& value)
    {
        return nodeLabel(value, 0);
    }
}

template <typename T>
BinaryTree<T>::BinaryTree() : root(nullptr), count(0)
{
	std::cout << "default constructor BinaryTree" << std::endl;
}

template <typename T>
BinaryTree<T>::BinaryTree(const BinaryTree& other) : root(copy_node(other.root)), count(other.count)
{
	std::cout << "copy constructor BinaryTree" << std::endl;
}

template <typename T>
BinaryTree<T>::~BinaryTree()
{
	this->clear_node(this->root);
	std::cout << "destructor BinaryTree" << std::endl;
}

template <typename T>
BinaryTree<T>& BinaryTree<T>::operator= (const BinaryTree& other)
{
	if (this != &other)
	{
		Node* new_root = copy_node(other.root);

		this->clear_node(this->root);
		this->root = new_root;
		this->count = other.count;

	}
	return *this;
}

template <typename T>
typename BinaryTree<T>::Node* BinaryTree<T>::copy_node(const Node* other) const
{
	if (!other)
		return nullptr;

	Node* copy = new Node(other->data);
	copy->left = copy_node(other->left);
	copy->right = copy_node(other->right);

	return copy;
}

template <typename T>
void BinaryTree<T>::clear_node(Node* node)
{
	if (!node)
		return;

	clear_node(node->left);
	clear_node(node->right);

	delete node;
}

template <typename T>
typename BinaryTree<T>::Node* BinaryTree<T>::insert_node(Node* node, const T& value, bool& added)
{
	if (!node)
	{
		added = true;
		return new Node(value);
	}

	if (value > node->data)
		node->right = insert_node(node->right, value, added);
	else if (value < node->data)
		node->left = insert_node(node->left, value, added);

	return node;
}

template <typename T>
typename BinaryTree<T>::Node* BinaryTree<T>::remove_node(Node* node, const T& value, bool& removed)
{
	if (!node)
		return nullptr;

	if (value < node->data)
	{
		node->left = remove_node(node->left, value, removed);
		return node;
	}
	if (value > node->data)
	{
		node->right = remove_node(node->right, value, removed);
		return node;
	}

	removed = true;

	if (!node->right)
	{
		Node* child = node->left;
		delete node;
		return child;
	}

	if (!node->left)
	{
		Node* child = node->right;
		delete node;
		return child;
	}

	Node* min_right = node->right;
	while (min_right->left)
		min_right = min_right->left;

	node->data = min_right->data;
	bool min_right_removed = false;
	node->right = remove_node(node->right, node->data, min_right_removed);

	return node;
}

template <typename T>
const typename BinaryTree<T>::Node* BinaryTree<T>::find_node(const Node* node, const T& value) const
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
void BinaryTree<T>::print_in_order(const Node* node) const
{
	if (!node)
		return;

	print_in_order(node->left);
	std::cout << node->data << "\n";
	print_in_order(node->right);
}

template <typename T>
void BinaryTree<T>::print_sideways(const Node* node, int level) const
{
	if (!node)
		return;

	print_sideways(node->right, level + 1);

	for (int i = 0; i < level; ++i)
		std::cout << "\t";
	// In the tree structure show only the short label, not the whole row
	std::cout << binary_tree_detail::nodeLabel(node->data) << "\n";

	print_sideways(node->left, level + 1);
}

template <typename T>
bool BinaryTree<T>::add(const T& value)
{
	bool added = false;
	root = insert_node(root, value, added);
	if (added) count++;
	return added;
}

template <typename T>
bool BinaryTree<T>::remove(const T& value)
{
	bool removed = false;
	root = remove_node(root, value, removed);
	if (removed) count--;
	return removed;
}

template <typename T> 
const T* BinaryTree<T>::find(const T& value) const
{
	const Node* node = find_node(root, value);

	return node ? &node->data : nullptr;
}

template <typename T>
void BinaryTree<T>::print() const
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
int BinaryTree<T>::size() const
{
	return count;
}

template <typename T>
bool BinaryTree<T>::is_empty() const
{
	return root == nullptr;
}