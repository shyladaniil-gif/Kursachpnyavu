#pragma once

#include <iterator>

// Lab 7. Class "Algorithm" - generalized algorithms written as templates
// over iterator pairs. They work both with the Iterator of our Container
// and with any STL iterators (std::set, std::vector, ...), just like the
// standard generalized algorithms.
class Algorithm
{
public:
    // call op for every element
    template <typename It, typename Op>
    static Op for_each(It first, It last, Op op)
    {
        for (; first != last; ++first)
            op(*first);
        return op;
    }

    // search for a value
    template <typename It, typename T>
    static It find(It first, It last, const T& value)
    {
        for (; first != last; ++first)
            if (*first == value)
                return first;
        return last;
    }

    // search for the first element satisfying the predicate
    template <typename It, typename Pred>
    static It find_if(It first, It last, Pred pred)
    {
        for (; first != last; ++first)
            if (pred(*first))
                return first;
        return last;
    }

    // count elements equal to the value
    template <typename It, typename T>
    static int count(It first, It last, const T& value)
    {
        int result = 0;
        for (; first != last; ++first)
            if (*first == value)
                ++result;
        return result;
    }

    // count elements satisfying the predicate
    template <typename It, typename Pred>
    static int count_if(It first, It last, Pred pred)
    {
        int result = 0;
        for (; first != last; ++first)
            if (pred(*first))
                ++result;
        return result;
    }

    // filter: copy elements satisfying the predicate to out
    template <typename It, typename Out, typename Pred>
    static Out filter(It first, It last, Out out, Pred pred)
    {
        for (; first != last; ++first)
            if (pred(*first))
            {
                *out = *first;
                ++out;
            }
        return out;
    }

    // minimum / maximum element
    template <typename It>
    static It min_element(It first, It last)
    {
        It result = first;
        if (first == last)
            return last;
        for (; first != last; ++first)
            if (*first < *result)
                result = first;
        return result;
    }

    template <typename It>
    static It max_element(It first, It last)
    {
        It result = first;
        if (first == last)
            return last;
        for (; first != last; ++first)
            if (*result < *first)
                result = first;
        return result;
    }

    // check order and universal properties
    template <typename It>
    static bool is_sorted(It first, It last)
    {
        if (first == last)
            return true;
        It next = first;
        for (++next; next != last; ++first, ++next)
            if (*next < *first)
                return false;
        return true;
    }

    template <typename It, typename Pred>
    static bool all_of(It first, It last, Pred pred)
    {
        for (; first != last; ++first)
            if (!pred(*first))
                return false;
        return true;
    }

    template <typename It, typename Pred>
    static bool any_of(It first, It last, Pred pred)
    {
        for (; first != last; ++first)
            if (pred(*first))
                return true;
        return false;
    }

    template <typename It, typename Pred>
    static bool none_of(It first, It last, Pred pred)
    {
        return !any_of(first, last, pred);
    }
};
