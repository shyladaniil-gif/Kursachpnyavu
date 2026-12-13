#pragma once

#include <iostream>

template <typename T>
class BinaryTree 
{
private:
	struct Node {
		T data;
		Node* right;
		Node* left;

		Node(const T& value) : data(value), right(nullptr), left(nullptr)
		{
			std::cout << "constructor Node" << std::endl;
		}

		~Node()
		{
			std::cout << "destructor Node" << std::endl;
		}
	};

	Node* root;
	int count;

	Node* copy_node(const Node* other) const;
	void clear_node(Node* node);
	Node* insert_node(Node* node, const T& value, bool& added);
	Node* remove_node(Node* node, const T& value, bool& removed);
	const Node* find_node(const Node* node, const T& value) const;
	void print_in_order(const Node* node) const;
	void print_sideways(const Node* node, int level = 0) const;

	template <typename Op>
	void for_each_node(const Node* node, Op& op) const;

public:
	BinaryTree();
	BinaryTree(const BinaryTree& other);
	~BinaryTree();

	BinaryTree& operator= (const BinaryTree& other);

	bool add(const T& value);
	bool remove(const T& value);
	const T* find(const T& value) const;
	void print() const;
	int size() const;
	bool is_empty() const;

	// Обход дерева: op вызывается для каждого элемента (для сохранения в файл)
	template <typename Op>
	void for_each(Op op) const;
};

//#include "BinaryTree.tpp"