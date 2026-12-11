#pragma once

#include <string>

template <typename T>
BinaryTree<T>::BinaryTree() : root(nullptr), count(0)
{
}

template <typename T>
BinaryTree<T>::BinaryTree(const BinaryTree& other)
	: root(copy_node(other.root)), count(other.count)
{
}

template <typename T>
BinaryTree<T>::~BinaryTree()
{
	clear_node(root);
}

template <typename T>
BinaryTree<T>& BinaryTree<T>::operator= (const BinaryTree& other)
{
	if (this != &other)
	{
		clear_node(root);
		root = copy_node(other.root);
		count = other.count;
	}
	return *this;
}

template <typename T>
typename BinaryTree<T>::Node* BinaryTree<T>::copy_node(const Node* other) const
{
	if (other == nullptr)
		return nullptr;

	Node* node = new Node(other->data);
	node->left = copy_node(other->left);
	node->right = copy_node(other->right);
	return node;
}

template <typename T>
void BinaryTree<T>::clear_node(Node* node)
{
	if (node == nullptr)
		return;

	clear_node(node->left);
	clear_node(node->right);
	delete node;
}

template <typename T>
typename BinaryTree<T>::Node* BinaryTree<T>::insert_node(Node* node, const T& value, bool& added)
{
	if (node == nullptr)
	{
		added = true;
		return new Node(value);
	}

	if (value < node->data)
		node->left = insert_node(node->left, value, added);
	else if (node->data < value)
		node->right = insert_node(node->right, value, added);
	// neither value < node->data nor node->data < value means the elements are equal
	else
		added = false;

	return node;
}

template <typename T>
typename BinaryTree<T>::Node* BinaryTree<T>::remove_node(Node* node, const T& value, bool& removed)
{
	if (node == nullptr)
		return nullptr;

	if (value < node->data)
	{
		node->left = remove_node(node->left, value, removed);
	}
	else if (node->data < value)
	{
		node->right = remove_node(node->right, value, removed);
	}
	else
	{
		removed = true;

		if (node->left == nullptr)
		{
			Node* right = node->right;
			node->right = nullptr;
			delete node;
			return right;
		}

		if (node->right == nullptr)
		{
			Node* left = node->left;
			node->left = nullptr;
			delete node;
			return left;
		}

		// Node has two children: replace its value with the smallest value
		// from the right subtree, then delete that node.
		Node* minNode = node->right;
		while (minNode->left != nullptr)
			minNode = minNode->left;

		T minValue = minNode->data;
		node->data = minValue;
		node->right = remove_node(node->right, minValue, removed);
	}

	return node;
}

template <typename T>
const typename BinaryTree<T>::Node* BinaryTree<T>::find_node(const Node* node, const T& value) const
{
	if (node == nullptr)
		return nullptr;

	if (value < node->data)
		return find_node(node->left, value);

	if (node->data < value)
		return find_node(node->right, value);

	return node;
}

template <typename T>
void BinaryTree<T>::print_in_order(const Node* node) const
{
	if (node == nullptr)
		return;

	print_in_order(node->left);
	std::cout << node->data << std::endl;
	print_in_order(node->right);
}

template <typename T>
void BinaryTree<T>::print_sideways(const Node* node, int level) const
{
	if (node == nullptr)
		return;

	print_sideways(node->right, level + 1);
	std::cout << std::string(level * 4, ' ') << node->data << std::endl;
	print_sideways(node->left, level + 1);
}

template <typename T>
bool BinaryTree<T>::add(const T& value)
{
	bool added = false;
	root = insert_node(root, value, added);
	if (added)
		++count;
	return added;
}

template <typename T>
bool BinaryTree<T>::remove(const T& value)
{
	bool removed = false;
	root = remove_node(root, value, removed);
	if (removed)
		--count;
	return removed;
}

template <typename T>
const T* BinaryTree<T>::find(const T& value) const
{
	const Node* node = find_node(root, value);
	return node == nullptr ? nullptr : &node->data;
}

template <typename T>
void BinaryTree<T>::print() const
{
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
