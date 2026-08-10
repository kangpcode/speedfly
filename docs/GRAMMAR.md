# SpeedFly Programming Language — Formal Grammar Specification (EBNF)

**SpeedFly Language — Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.**

---

## 1. Overview & Lexical Structure

SpeedFly is a statically-typed, modern multi-paradigm language combining the OOP expressiveness of Java with the clean syntax and concurrency model of Go.

### 1.1 Comments & Whitespace
```ebnf
Whitespace      ::= (' ' | '\t' | '\r' | '\n')+ ;
SingleLineComment ::= '//' { any_character - '\n' } '\n' ;
MultiLineComment  ::= '/*' { any_character } '*/' ;
Comment         ::= SingleLineComment | MultiLineComment ;
```

### 1.2 Identifiers & Literals
```ebnf
Letter          ::= 'a'..'z' | 'A'..'Z' | '_' ;
Digit           ::= '0'..'9' ;
HexDigit        ::= Digit | 'a'..'f' | 'A'..'F' ;

Identifier      ::= Letter { Letter | Digit } ;
TypeIdentifier  ::= ('A'..'Z') { Letter | Digit } ;

IntegerLiteral  ::= Digit { Digit } | '0x' HexDigit { HexDigit } ;
FloatLiteral    ::= Digit { Digit } '.' Digit { Digit } ;
BooleanLiteral  ::= 'true' | 'false' ;
NullLiteral     ::= 'null' ;

StringLiteral   ::= '"' { StringChar | Interpolation } '"' ;
StringChar      ::= ( any_unicode_character - ( '"' | '\\' | '$' ) )
                  | '\\' ( 'n' | 't' | 'r' | '\\' | '"' | '$' ) ;
Interpolation   ::= '${' Expression '}' ;
```

---

## 2. Program & Declarations

### 2.1 Program Structure
```ebnf
Program         ::= [ PackageDecl ] { ImportDecl } { TopLevelDecl } ;

PackageDecl     ::= 'package' Identifier ;
ImportDecl      ::= 'import' StringLiteral [ 'as' Identifier ] ;

TopLevelDecl    ::= ClassDecl
                  | FunctionDecl
                  | UIDecl
                  | ComponentDecl
                  | VarDecl
                  | LetDecl ;
```

### 2.2 Classes & Object-Oriented Syntax
```ebnf
ClassDecl       ::= 'class' TypeIdentifier [ 'extends' TypeIdentifier ] '{' { ClassMember } '}' ;

ClassMember     ::= FieldDecl | MethodDecl | ConstructorDecl ;

FieldDecl       ::= ( 'var' | 'let' ) Identifier ':' Type [ '=' Expression ] ;
ConstructorDecl ::= 'func' 'new' '(' [ ParameterList ] ')' [ '->' TypeIdentifier ] Block ;
MethodDecl      ::= 'func' Identifier '(' [ ParameterList ] ')' [ '->' Type ] Block ;
```

### 2.3 Functions & Parameters
```ebnf
FunctionDecl    ::= 'func' Identifier '(' [ ParameterList ] ')' [ '->' Type ] Block ;

ParameterList   ::= Parameter { ',' Parameter } ;
Parameter       ::= Identifier ':' Type [ '=' Expression ] ;

Type            ::= PrimitiveType
                  | TypeIdentifier
                  | FlowType
                  | ArrayType
                  | MapType
                  | FunctionType ;

PrimitiveType   ::= 'Int' | 'Float' | 'String' | 'Bool' | 'Void' | 'Any' ;
FlowType        ::= 'flow' '<' Type '>' ;
ArrayType       ::= '[' Type ']' ;
MapType         ::= 'Map' '<' Type ',' Type '>' ;
FunctionType    ::= 'func' '(' [ TypeList ] ')' '->' Type ;
TypeList        ::= Type { ',' Type } ;
```

---

## 3. Concurrency & Flow Primitives

```ebnf
WingStatement   ::= 'wing' Block ;
FlowSend        ::= Identifier '<-' Expression ;
FlowReceive     ::= '<-' Expression ;
SparkStatement  ::= 'spark' '(' Expression ')' Block ;
GlideExpr       ::= 'glide' Expression ;
```

---

## 4. UI & Component Declarations (SFUI)

```ebnf
UIDecl          ::= 'ui' TypeIdentifier '{' { UIMember } '}' ;
UIMember        ::= StateDecl | MethodDecl | UIBuildMethod ;

ComponentDecl   ::= 'component' TypeIdentifier '(' [ ParameterList ] ')' '{' { ComponentMember } '}' ;
ComponentMember ::= StateDecl | LifecycleHook | MethodDecl | UIBuildMethod ;

StateDecl       ::= '@state' ( 'var' | 'let' ) Identifier [ ':' Type ] '=' Expression ;
LifecycleHook   ::= ( 'onMount' | 'onUnmount' | 'onUpdate' ) Block ;
UIBuildMethod   ::= 'build' '(' ')' '->' 'Element' Block ;

UIElementExpr   ::= TypeIdentifier '{' [ UIPropertyList ] [ UIChildrenList ] '}' ;
UIPropertyList  ::= UIProperty { ',' UIProperty } ;
UIProperty      ::= Identifier ':' Expression ;
UIChildrenList  ::= { UIElementExpr | Expression } ;
```

---

## 5. Statements

```ebnf
Statement       ::= VarDecl
                  | LetDecl
                  | AssignmentStmt
                  | ReturnStmt
                  | IfStmt
                  | WhileStmt
                  | ForStmt
                  | WingStatement
                  | SparkStatement
                  | ExpressionStmt
                  | Block ;

Block           ::= '{' { Statement } '}' ;

VarDecl         ::= 'var' Identifier [ ':' Type ] '=' Expression ;
LetDecl         ::= 'let' Identifier [ ':' Type ] '=' Expression ;

AssignmentStmt  ::= LeftHandSide ( '=' | '+=' | '-=' | '*=' | '/=' ) Expression ;
LeftHandSide    ::= Identifier { '.' Identifier | '[' Expression ']' } ;

ReturnStmt      ::= 'return' [ Expression ] ;

IfStmt          ::= 'if' '(' Expression ')' Block [ 'else' ( IfStmt | Block ) ] ;
WhileStmt       ::= 'while' '(' Expression ')' Block ;
ForStmt         ::= 'for' '(' ( ForClassic | ForIn ) ')' Block ;
ForClassic      ::= [ Statement ] ';' [ Expression ] ';' [ Expression ] ;
ForIn           ::= Identifier 'in' Expression ;

ExpressionStmt  ::= Expression ;
```

---

## 6. Expressions & Precedence

Precedence (Lowest to Highest):
1. Assignment (`=`, `+=`, `-=`, etc.)
2. Logical OR (`||`)
3. Logical AND (`&&`)
4. Bitwise OR (`|`), XOR (`^`), AND (`&`)
5. Equality (`==`, `!=`)
6. Relational (`<`, `<=`, `>`, `>=`)
7. Additive (`+`, `-`)
8. Multiplicative (`*`, `/`, `%`)
9. Unary Prefix (`!`, `-`, `+`, `<-` receive)
10. Primary, Call, Member Access (`.`, `()`, `[]`, Struct/Class instantiation `{}`)

```ebnf
Expression      ::= LogicalOrExpr ;
LogicalOrExpr   ::= LogicalAndExpr { '||' LogicalAndExpr } ;
LogicalAndExpr  ::= EqualityExpr { '&&' EqualityExpr } ;
EqualityExpr    ::= RelationalExpr { ( '==' | '!=' ) RelationalExpr } ;
RelationalExpr  ::= AdditiveExpr { ( '<' | '<=' | '>' | '>=' ) AdditiveExpr } ;
AdditiveExpr    ::= MultiplicativeExpr { ( '+' | '-' ) MultiplicativeExpr } ;
MultiplicativeExpr ::= UnaryExpr { ( '*' | '/' | '%' ) UnaryExpr } ;
UnaryExpr       ::= ( '!' | '-' | '+' | '<-' | 'glide' ) UnaryExpr | PostfixExpr ;

PostfixExpr     ::= PrimaryExpr { CallSuffix | MemberSuffix | IndexSuffix | StructInitSuffix } ;
CallSuffix      ::= '(' [ ArgumentList ] ')' ;
MemberSuffix    ::= '.' Identifier ;
IndexSuffix     ::= '[' Expression ']' ;
StructInitSuffix::= '{' [ FieldInitList ] '}' ;

ArgumentList    ::= Expression { ',' Expression } ;
FieldInitList   ::= FieldInit { ',' FieldInit } ;
FieldInit       ::= Identifier ':' Expression ;

PrimaryExpr     ::= Identifier
                  | IntegerLiteral
                  | FloatLiteral
                  | StringLiteral
                  | BooleanLiteral
                  | NullLiteral
                  | ArrayLiteral
                  | MapLiteral
                  | '(' Expression ')'
                  | WingStatement
                  | UIElementExpr ;

ArrayLiteral    ::= '[' [ Expression { ',' Expression } ] ']' ;
MapLiteral      ::= '{' [ MapEntry { ',' MapEntry } ] '}' ;
MapEntry        ::= Expression ':' Expression ;
```

---

**SpeedFly Language — Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.**
