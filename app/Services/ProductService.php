<?php

declare(strict_types=1);

namespace App\Services;

use App\DTOs\ProductDTO;
use App\Jobs\SendProductCreatedNotificationJob;
use App\Models\Product;
use Illuminate\Support\Facades\DB;

class ProductService
{
    public function create(ProductDTO $dto, ?int $userId = null): Product
    {
        $data = $dto->toArray();

        if ($userId !== null) {
            $data['user_id'] = $userId;
        }

        // Атомарне збереження + диспетчеринг фонової задачі після транзакції (лаб. 9).
        $product = DB::transaction(function () use ($data): Product {
            return Product::create($data);
        });

        SendProductCreatedNotificationJob::dispatch($product);

        return $product;
    }

    public function update(Product $product, ProductDTO $dto): Product
    {
        $product->update($dto->toArray());

        return $product->fresh();
    }
}
