---
order: 7
title: Blood Editor Setup: VS Code, Neovim, Zed and blood lsp · Blood Harbor
h1: Blood editor and LSP setup
description: Set up an editor for the Blood programming language (v0.0.25): blood lsp in Neovim, syntax highlighting for Neovim, Zed and Sublime Text, VS Code extensions, and what the language server supports today.
keyword: blood lsp, blood vscode, blood neovim, blood editor setup, blood zed
summary: Configure blood lsp and syntax highlighting in Neovim, Zed, Sublime Text and VS Code.
cta: Starter Templates
cta_text: Prefer to start from a working project?
packages: syntax, tree_sitter
tools: blood-snippets
related: install-blood, blood-hello-world, blood-ai-coding-agents
---

# Blood editor and LSP setup

Blood ships a language server, `blood lsp`, and editor support lives in the `editors/` folder of the [Blood repository](https://github.com/anomalyco/blood/tree/v0.0.25/editors). This guide collects the setup for Neovim, Zed, Sublime Text and VS Code, based on the official editor docs for v0.0.25.

## What blood lsp does today

`blood lsp` speaks the Language Server Protocol over standard input and output. According to the official Neovim docs, it publishes diagnostics and supports document sync, hover, go to definition, document symbols, workspace symbols and folding ranges. It is read-only for now: **completion, formatting, rename and find references are not supported yet**.

Make sure `blood` is on your PATH first:

~~~sh
blood --version
~~~

## Neovim

The official `blood.nvim` files provide filetype detection for `.blood`, indentation and comment settings on Neovim 0.10+. Tree-sitter highlighting and `blood lsp` need Neovim 0.11+.

With `lazy.nvim`, from GitHub:

~~~lua
{
  "anomalyco/blood",
  rtp = "editors/nvim",
}
~~~

Then enable the language server in `init.lua`:

~~~lua
vim.lsp.config("blood", {
  cmd = { "blood", "lsp" },
  filetypes = { "blood" },
  root_dir = function(bufnr, on_dir)
    local name = vim.api.nvim_buf_get_name(bufnr)
    local root = vim.fs.root(name, "workspace.blood")
      or vim.fs.root(name, "package.blood")
      or vim.fs.root(name, ".git")
    if root then
      on_dir(root)
    end
  end,
})
vim.lsp.enable("blood")
~~~

Checking `workspace.blood` before `package.blood` attaches files in workspace members at the workspace root.

For Tree-sitter highlighting, register the grammar mirror `https://github.com/anomalyco/tree-sitter-blood` with `nvim-treesitter`. Neovim 0.10 cannot load this parser because it uses Tree-sitter ABI 15.

## Zed

The Zed extension in `editors/zed/` provides syntax highlighting and language configuration. The official docs say language server configuration for Zed is planned for a follow-up release. To try it, use **zed: install dev extension** and select the `editors/zed/` folder of a Blood checkout.

## Sublime Text

`editors/sublime/blood.tmLanguage` is a TextMate-style syntax file with `fileTypes: ["blood"]`. The Sublime README in the Blood repository explains where to put it.

## VS Code and Cursor

The Blood repository does not ship a first-party VS Code extension in v0.0.25. Community extensions named "Blood" exist on the Visual Studio Marketplace; check the publisher and source before installing one, as with any extension. For snippets, [blood-snippets](../../tools/#blood-snippets) provides Blood snippets for VS Code, Cursor and Neovim.

Any editor can still use the compiler directly: run `blood check` or `blood test` in a terminal or a task runner, and read the diagnostics it prints.

## Without an editor plugin

Blood's command line covers a lot of what an IDE does:

| Command | Use |
|---|---|
| `blood check` | Type and ownership checks |
| `blood lint` | Soundness, style and dead-code lints |
| `blood show NAME --sig` | Show a symbol's signature or source |
| `blood map --sig` | Outline of a package or the standard library |
| `blood guide` | Built-in language guide |

## See also

- [How to install Blood](../install-blood/)
- [Common Blood errors](../blood-common-errors/)
- [Blood and AI coding agents](../blood-ai-coding-agents/)
- [Tools](../../tools/)
