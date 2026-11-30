<?php

declare(strict_types=1);

namespace App\Services;

use App\DTOs\ProductDTO;
use App\Models\Product;

class ProductService
{
    public function create(ProductDTO $dto, ?int $userId = null): Product
    {
        $data = $dto->toArray();

        if ($userId !== null) {
            $data['user_id'] = $userId;
        }

        return Product::create($data);
    }

    public function update(Product $product, ProductDTO $dto): Product
    {
        $product->update($dto->toArray());

        return $product->fresh();
    }
}
