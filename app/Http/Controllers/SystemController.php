<?php

declare(strict_types=1);

namespace App\Http\Controllers;

use Illuminate\Http\JsonResponse;

/**
 * Службові ендпоінти моніторингу (лаб. 5).
 *
 * Винесені з Closure-маршрутів у контролер, щоб `php artisan route:cache`
 * міг повністю серіалізувати карту маршрутів без анонімних функцій.
 */
class SystemController extends Controller
{
    public function health(): JsonResponse
    {
        return response()->json([
            'status' => 'OK',
            'service' => 'supermarket-api',
            'timestamp' => now()->toIso8601String(),
        ]);
    }

    public function info(): JsonResponse
    {
        return response()->json([
            'app' => config('app.name'),
            'laravel' => app()->version(),
            'php' => PHP_VERSION,
            'environment' => app()->environment(),
        ]);
    }
}
