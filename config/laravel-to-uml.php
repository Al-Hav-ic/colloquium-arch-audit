<?php

return [
    /**
     * Default route to see the UML diagram.
     */
    'route' => '/uml',

    /**
     * You can turn on or off the indexing of specific types
     * of classes. By default, LTU processes only controllers
     * and models.
     */
    'casts' => false,
    'channels' => false,
    'commands' => false,
    'components' => false,
    'controllers' => true,
    'events' => false,
    'exceptions' => false,
    'jobs' => false,
    'listeners' => false,
    'mails' => false,
    'middlewares' => false,
    'models' => true,
    'notifications' => false,
    'observers' => false,
    'policies' => true,
    'providers' => false,
    'requests' => true,
    'resources' => true,
    'rules' => false,

    /**
     * You can define specific nomnoml styling.
     * For more information: https://github.com/skanaar/nomnoml
     */
    'style' => [
        'background' => '#FFFFFF',
        'stroke' => '#0F172A',
        'arrowSize' => 1,
        'bendSize' => 0.3,
        'direction' => 'down',
        'gutter' => 5,
        'edgeMargin' => 0,
        'gravity' => 1,
        'edges' => 'rounded',
        'fill' => '#DBEAFE',
        'fillArrows' => false,
        'font' => 'Arial',
        'fontSize' => 12,
        'leading' => 1.25,
        'lineWidth' => 1.5,
        'padding' => 8,
        'spacing' => 30,
        'title' => 'none',
        'zoom' => 1,
        'acyclicer' => 'greedy',
        'ranker' => 'longest-path',
    ],

    /**
     * Specific files can be excluded if need be.
     * By default, all default Laravel classes are ignored.
     */
    'excludeFiles' => [
        'Http/Kernel.php',
        'Console/Kernel.php',
        'Exceptions/Handler.php',
        'Http/Controllers/Controller.php',
        'Http/Middleware/Authenticate.php',
        'Http/Middleware/EncryptCookies.php',
        'Http/Middleware/PreventRequestsDuringMaintenance.php',
        'Http/Middleware/RedirectIfAuthenticated.php',
        'Http/Middleware/TrimStrings.php',
        'Http/Middleware/TrustHosts.php',
        'Http/Middleware/TrustProxies.php',
        'Http/Middleware/VerifyCsrfToken.php',
        'Providers/AppServiceProvider.php',
        'Providers/AuthServiceProvider.php',
        'Providers/BroadcastServiceProvider.php',
        'Providers/EventServiceProvider.php',
        'Providers/RouteServiceProvider.php',

        // Службові класи лабораторних 1–4 не є частиною архітектури
        // вебзастосунку та створюють колізії простих імен у діаграмі.
        'Core/',
        'Domain/',
        'Interfaces/',
        'Traits/',
        'Tasks/',
        'Models/EntityArray.php',
        'Services/Calculator.php',
        'Services/ConsoleLogger.php',
        'Services/DataProcessor.php',
        'Services/EntityFunctions.php',
        'Services/EntityService.php',
        'Services/FileLogger.php',

        // Легасі-контролери лабораторних 5–6 (дублюють Web/Api-контролери).
        'Http/Controllers/CartController.php',
        'Http/Controllers/CategoryController.php',
        'Http/Controllers/DiscountController.php',
        'Http/Controllers/OrderController.php',
        'Http/Controllers/ProductController.php',
        'Http/Controllers/ReviewController.php',
        'Http/Middleware/CheckAppClient.php',
    ],

    /**
     * In case you changed any of the default directories
     * for different classes, please amend below.
     */
    'directories' => [
        'casts' => 'Casts/',
        'channels' => 'Broadcasting/',
        'commands' => 'Console/Commands/',
        'components' => 'View/Components/',
        'controllers' => 'Http/Controllers/',
        'events' => 'Events/',
        'exceptions' => 'Exceptions/',
        'jobs' => 'Jobs/',
        'listeners' => 'Listeners/',
        'mails' => 'Mail/',
        'middlewares' => 'Http/Middleware/',
        'models' => 'Models/',
        'notifications' => 'Notifications/',
        'observers' => 'Observers/',
        'policies' => 'Policies/',
        'providers' => 'Providers/',
        'requests' => 'Http/Requests/',
        'resources' => 'Http/Resources/',
        'rules' => 'Rules/',
    ],
];
